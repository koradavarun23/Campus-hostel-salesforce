/**
 * @description Server-side controller for the availableRoomsFinder Lightning Web Component.
 */
public with sharing class HostelRoomController {
    public class RoomWrapper {
        @AuraEnabled public Id roomId;
        @AuraEnabled public String roomNumber;
        @AuraEnabled public String roomCode;
        @AuraEnabled public String hostelName;
        @AuraEnabled public String hostelType;
        @AuraEnabled public String roomTier;
        @AuraEnabled public Integer floor;
        @AuraEnabled public Integer capacity;
        @AuraEnabled public Integer occupiedBeds;
        @AuraEnabled public Integer availableBeds;
        @AuraEnabled public Boolean isRecommended;
        @AuraEnabled public String strategyUsed;
        @AuraEnabled public Boolean canAllot;
    }

    /**
     * @description Returns operational rooms with available beds, tagging the OOP-recommended room when requestId is provided.
     */
    @AuraEnabled(cacheable=true)
    public static List<RoomWrapper> getAvailableRooms(Id requestId, String roomTierFilter) {
        Hostel_Request__c req = null;
        Hostel_Student__c student = null;
        Id preferredHostelId = null;

        if (requestId != null) {
            List<Hostel_Request__c> reqs = [
                SELECT Id, Status__c, Preferred_Hostel__c, Preferred_Room_Tier__c,
                       Is_Exception_Request__c, Exception_Category__c, Exception_Justification__c,
                       Seniority_Score__c, Student__c,
                       Student__r.Id, Student__r.Gender__c, Student__r.Academic_Year__c
                FROM Hostel_Request__c
                WHERE Id = :requestId
                LIMIT 1
            ];
            if (!reqs.isEmpty()) {
                req = reqs[0];
                preferredHostelId = req.Preferred_Hostel__c;
                student = req.Student__r;
            }
        }

        List<Room__c> candidates;
        Boolean filterByTier = String.isNotBlank(roomTierFilter) && roomTierFilter != 'All';

        if (preferredHostelId != null && filterByTier) {
            candidates = [
                SELECT Id, Name, Room_Code__c, Room_Tier__c, Floor__c, Capacity__c, Occupied_Beds__c,
                       Available_Beds__c, Maintenance_Status__c, Hostel__c, Hostel__r.Name, Hostel__r.Hostel_Type__c
                FROM Room__c
                WHERE Hostel__c = :preferredHostelId
                AND Maintenance_Status__c = 'Operational'
                AND Available_Beds__c > 0
                AND Room_Tier__c = :roomTierFilter
                ORDER BY Available_Beds__c DESC, Name ASC
            ];
        } else if (preferredHostelId != null) {
            candidates = [
                SELECT Id, Name, Room_Code__c, Room_Tier__c, Floor__c, Capacity__c, Occupied_Beds__c,
                       Available_Beds__c, Maintenance_Status__c, Hostel__c, Hostel__r.Name, Hostel__r.Hostel_Type__c
                FROM Room__c
                WHERE Hostel__c = :preferredHostelId
                AND Maintenance_Status__c = 'Operational'
                AND Available_Beds__c > 0
                ORDER BY Available_Beds__c DESC, Name ASC
            ];
        } else if (filterByTier) {
            candidates = [
                SELECT Id, Name, Room_Code__c, Room_Tier__c, Floor__c, Capacity__c, Occupied_Beds__c,
                       Available_Beds__c, Maintenance_Status__c, Hostel__c, Hostel__r.Name, Hostel__r.Hostel_Type__c
                FROM Room__c
                WHERE Maintenance_Status__c = 'Operational'
                AND Available_Beds__c > 0
                AND Room_Tier__c = :roomTierFilter
                ORDER BY Hostel__r.Name ASC, Name ASC
            ];
        } else {
            candidates = [
                SELECT Id, Name, Room_Code__c, Room_Tier__c, Floor__c, Capacity__c, Occupied_Beds__c,
                       Available_Beds__c, Maintenance_Status__c, Hostel__c, Hostel__r.Name, Hostel__r.Hostel_Type__c
                FROM Room__c
                WHERE Maintenance_Status__c = 'Operational'
                AND Available_Beds__c > 0
                ORDER BY Hostel__r.Name ASC, Name ASC
            ];
        }

        Id recommendedRoomId = null;
        String strategyName = 'AvailabilityList';
        Boolean requestCanAllot = false;

        if (req != null) {
            IRoomAllocationStrategy strategy = AllocationStrategyFactory.getStrategy(req);
            strategyName = strategy.getStrategyName();
            Room__c bestRoom = strategy.selectBestRoom(req, student, candidates);
            if (bestRoom != null) {
                recommendedRoomId = bestRoom.Id;
            }
            requestCanAllot = (req.Status__c != 'Allotted' && req.Status__c != 'Rejected' && req.Status__c != 'Expired');
        }

        List<RoomWrapper> wrappers = new List<RoomWrapper>();
        for (Room__c r : candidates) {
            RoomWrapper w = new RoomWrapper();
            w.roomId = r.Id;
            w.roomNumber = r.Name;
            w.roomCode = r.Room_Code__c;
            w.hostelName = r.Hostel__r != null ? r.Hostel__r.Name : '';
            w.hostelType = r.Hostel__r != null ? r.Hostel__r.Hostel_Type__c : '';
            w.roomTier = r.Room_Tier__c;
            w.floor = r.Floor__c != null ? Integer.valueOf(r.Floor__c) : 0;
            w.capacity = r.Capacity__c != null ? Integer.valueOf(r.Capacity__c) : 0;
            w.occupiedBeds = r.Occupied_Beds__c != null ? Integer.valueOf(r.Occupied_Beds__c) : 0;
            w.availableBeds = r.Available_Beds__c != null ? Integer.valueOf(r.Available_Beds__c) : 0;
            w.isRecommended = (r.Id == recommendedRoomId);
            w.strategyUsed = strategyName;
            w.canAllot = requestCanAllot;
            wrappers.add(w);
        }
        return wrappers;
    }

    /**
     * @description Creates an Active Room_Allotment__c record for the given request and room, surfacing clear errors to LWC.
     */
    @AuraEnabled
    public static Id allotRoomToRequest(Id requestId, Id roomId) {
        if (requestId == null || roomId == null) {
            throw new AuraHandledException('Both Hostel Request ID and Room ID are required.');
        }

        Hostel_Request__c req = [
            SELECT Id, Status__c, Student__c, Is_Exception_Request__c
            FROM Hostel_Request__c
            WHERE Id = :requestId
            LIMIT 1
        ];

        if (req.Status__c == 'Allotted') {
            throw new AuraHandledException('This request is already Allotted.');
        }
        if (req.Status__c == 'Rejected' || req.Status__c == 'Expired') {
            throw new AuraHandledException('Cannot allot a room to a ' + req.Status__c + ' request.');
        }

        Room_Allotment__c allotment = new Room_Allotment__c(
            Student__c = req.Student__c,
            Room__c = roomId,
            Hostel_Request__c = req.Id,
            Allotment_Date__c = Date.today(),
            Status__c = 'Active',
            Exception_Override__c = req.Is_Exception_Request__c
        );

        try {
            insert allotment;
            return allotment.Id;
        } catch (DmlException ex) {
            throw new AuraHandledException(ex.getDmlMessage(0));
        }
    }
}
