/**
 * @description Bulkified handler for Room_Allotment__c validating capacity/gender, syncing Hostel occupancy, updating requests, and firing async events.
 */
public with sharing class RoomAllotmentTriggerHandler {
    @TestVisible
    private static Boolean bypassPermissionOverride;

    /**
     * @description Validates room capacity, operational status, and gender compatibility before saving allotments.
     */
    public static void handleBeforeSave(List<Room_Allotment__c> newList, Map<Id, Room_Allotment__c> oldMap) {
        if (TriggerControl.isDisabled()) {
            return;
        }

        Set<Id> roomIds = new Set<Id>();
        Set<Id> studentIds = new Set<Id>();
        List<Room_Allotment__c> activeCandidates = new List<Room_Allotment__c>();

        for (Room_Allotment__c allot : newList) {
            Boolean becomingActive = allot.Status__c == 'Active' && (oldMap == null || oldMap.get(allot.Id).Status__c != 'Active' || oldMap.get(allot.Id).Room__c != allot.Room__c);
            if (becomingActive && allot.Room__c != null) {
                activeCandidates.add(allot);
                roomIds.add(allot.Room__c);
                if (allot.Student__c != null) {
                    studentIds.add(allot.Student__c);
                }
            }
        }

        if (activeCandidates.isEmpty()) {
            return;
        }

        Map<Id, Room__c> roomMap = new Map<Id, Room__c>([
            SELECT Id, Name, Capacity__c, Occupied_Beds__c, Maintenance_Status__c, Hostel__r.Hostel_Type__c
            FROM Room__c
            WHERE Id IN :roomIds
        ]);

        Map<Id, Hostel_Student__c> studentMap = new Map<Id, Hostel_Student__c>([
            SELECT Id, Name, Gender__c
            FROM Hostel_Student__c
            WHERE Id IN :studentIds
        ]);

        Hostel_Rule_Config__mdt cfg = HostelConfigService.getRuleConfig();
        Boolean bypassPerms = (Test.isRunningTest() && bypassPermissionOverride != null)
            ? bypassPermissionOverride
            : FeatureManagement.checkPermission('Bypass_Hostel_Rules');
        Map<Id, Integer> pendingBedsByRoom = new Map<Id, Integer>();

        for (Room_Allotment__c allot : activeCandidates) {
            Room__c room = roomMap.get(allot.Room__c);
            Hostel_Student__c student = studentMap.get(allot.Student__c);
            if (room == null) {
                continue;
            }

            Boolean allowOverride = (allot.Exception_Override__c == true && cfg.Allow_Exception_Override__c == true) || bypassPerms;

            if (room.Maintenance_Status__c != 'Operational' && !bypassPerms) {
                allot.Room__c.addError('Room ' + room.Name + ' is Under Maintenance and cannot accept allotments.');
                continue;
            }

            if (!allowOverride && student != null && !BaseAllocationStrategy.isGenderCompatible(room.Hostel__r.Hostel_Type__c, student.Gender__c)) {
                allot.Student__c.addError('Student gender (' + student.Gender__c + ') is incompatible with ' + room.Hostel__r.Hostel_Type__c + ' hostel.');
                continue;
            }

            Integer currentOccupied = room.Occupied_Beds__c != null ? Integer.valueOf(room.Occupied_Beds__c) : 0;
            Integer batchAdded = pendingBedsByRoom.containsKey(room.Id) ? pendingBedsByRoom.get(room.Id) : 0;
            Integer capacity = room.Capacity__c != null ? Integer.valueOf(room.Capacity__c) : 0;

            if (!allowOverride && (currentOccupied + batchAdded + 1) > capacity) {
                allot.Room__c.addError('Room ' + room.Name + ' is already at full capacity (' + capacity + ' beds).');
                continue;
            }

            pendingBedsByRoom.put(room.Id, batchAdded + 1);
        }
    }

    /**
     * @description Syncs Hostel__c.Total_Occupied_Beds__c, updates source Hostel_Request__c, publishes Platform Event, and enqueues Queueable notification.
     */
    public static void handleAfterChange(List<Room_Allotment__c> newList, Map<Id, Room_Allotment__c> oldMap) {
        if (TriggerControl.isDisabled()) {
            return;
        }
        List<SObject> sourceRecords = newList != null ? (List<SObject>) newList : (List<SObject>) oldMap.values();
        List<SObject> unprocessed = TriggerControl.filterUnprocessed(Trigger.operationType, sourceRecords);
        if (unprocessed.isEmpty()) {
            return;
        }

        Set<Id> roomIds = new Set<Id>();
        Set<Id> newActiveAllotIds = new Set<Id>();
        Map<Id, Id> reqToRoomMap = new Map<Id, Id>();

        if (newList != null) {
            for (SObject sobj : unprocessed) {
                Room_Allotment__c allot = (Room_Allotment__c) sobj;
                if (allot.Room__c != null) {
                    roomIds.add(allot.Room__c);
                }
                if (oldMap != null && oldMap.containsKey(allot.Id) && oldMap.get(allot.Id).Room__c != null) {
                    roomIds.add(oldMap.get(allot.Id).Room__c);
                }
                Boolean isNewlyActive = allot.Status__c == 'Active' && (oldMap == null || oldMap.get(allot.Id).Status__c != 'Active');
                if (isNewlyActive) {
                    newActiveAllotIds.add(allot.Id);
                    if (allot.Hostel_Request__c != null) {
                        reqToRoomMap.put(allot.Hostel_Request__c, allot.Room__c);
                    }
                }
            }
        }
        if (oldMap != null && newList == null) {
            for (SObject sobj : unprocessed) {
                Room_Allotment__c oldAllot = (Room_Allotment__c) sobj;
                if (oldAllot.Room__c != null) {
                    roomIds.add(oldAllot.Room__c);
                }
            }
        }

        syncHostelOccupancy(roomIds);
        markRequestsAllotted(reqToRoomMap);
        publishEventsAndNotify(newActiveAllotIds, new List<Id>(reqToRoomMap.keySet()));
    }

    private static void syncHostelOccupancy(Set<Id> roomIds) {
        if (roomIds.isEmpty()) {
            return;
        }
        Set<Id> hostelIds = new Set<Id>();
        for (Room__c r : [SELECT Hostel__c FROM Room__c WHERE Id IN :roomIds AND Hostel__c != null]) {
            hostelIds.add(r.Hostel__c);
        }
        if (hostelIds.isEmpty()) {
            return;
        }

        Map<Id, Integer> activeBedsByHostel = new Map<Id, Integer>();
        for (Id hId : hostelIds) {
            activeBedsByHostel.put(hId, 0);
        }
        for (AggregateResult ar : [
            SELECT Room__r.Hostel__c hostelId, COUNT(Id) activeCount
            FROM Room_Allotment__c
            WHERE Status__c = 'Active' AND Room__r.Hostel__c IN :hostelIds
            GROUP BY Room__r.Hostel__c
        ]) {
            activeBedsByHostel.put((Id) ar.get('hostelId'), (Integer) ar.get('activeCount'));
        }

        List<Hostel__c> hostelsToUpdate = new List<Hostel__c>();
        for (Id hId : activeBedsByHostel.keySet()) {
            hostelsToUpdate.add(new Hostel__c(Id = hId, Total_Occupied_Beds__c = activeBedsByHostel.get(hId)));
        }
        if (!hostelsToUpdate.isEmpty()) {
            update hostelsToUpdate;
        }
    }

    private static void markRequestsAllotted(Map<Id, Id> reqToRoomMap) {
        if (reqToRoomMap.isEmpty()) {
            return;
        }
        List<Hostel_Request__c> toUpdate = new List<Hostel_Request__c>();
        for (Hostel_Request__c req : [
            SELECT Id, Status__c, Allotted_Room__c
            FROM Hostel_Request__c
            WHERE Id IN :reqToRoomMap.keySet()
        ]) {
            Id targetRoomId = reqToRoomMap.get(req.Id);
            if (req.Status__c != 'Allotted' || req.Allotted_Room__c != targetRoomId) {
                req.Status__c = 'Allotted';
                req.Allotted_Room__c = targetRoomId;
                toUpdate.add(req);
            }
        }
        if (!toUpdate.isEmpty()) {
            update toUpdate;
        }
    }

    private static void publishEventsAndNotify(Set<Id> allotIds, List<Id> requestIds) {
        if (allotIds.isEmpty()) {
            return;
        }
        List<Hostel_Allotment_Event__e> events = new List<Hostel_Allotment_Event__e>();
        for (Room_Allotment__c allot : [
            SELECT Id, Exception_Override__c, Room__r.Name, Room__r.Hostel__r.Name
            FROM Room_Allotment__c
            WHERE Id IN :allotIds
        ]) {
            events.add(new Hostel_Allotment_Event__e(
                Allotment_Id__c = allot.Id,
                Hostel_Name__c = allot.Room__r != null && allot.Room__r.Hostel__r != null ? allot.Room__r.Hostel__r.Name : '',
                Room_Number__c = allot.Room__r != null ? allot.Room__r.Name : '',
                Is_Exception__c = allot.Exception_Override__c
            ));
        }
        if (!events.isEmpty()) {
            EventBus.publish(events);
        }

        if (!requestIds.isEmpty() && !System.isBatch() && !System.isQueueable() && !HostelConfigService.areNotificationsDisabled()) {
            System.enqueueJob(new AllotmentNotificationQueueable(requestIds));
        }
    }
}
