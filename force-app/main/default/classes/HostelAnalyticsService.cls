/**
 * @description Demonstrates parent-to-child, child-to-parent, and aggregate SOQL queries using bind variables.
 */
public with sharing class HostelAnalyticsService {
    public class HostelSummaryDTO {
        @AuraEnabled public Id hostelId;
        @AuraEnabled public String hostelName;
        @AuraEnabled public String hostelType;
        @AuraEnabled public Integer totalRooms;
        @AuraEnabled public Integer activeAllotments;
    }

    /**
     * @description Parent-to-child relationship query fetching Hostels with nested Operational Rooms.
     */
    public static List<Hostel__c> getHostelsWithOperationalRooms(String hostelTypeFilter) {
        if (String.isBlank(hostelTypeFilter)) {
            return [
                SELECT Id, Name, Hostel_Code__c, Hostel_Type__c, Total_Capacity__c, Total_Occupied_Beds__c,
                    (SELECT Id, Name, Room_Tier__c, Capacity__c, Occupied_Beds__c, Available_Beds__c
                     FROM Rooms__r
                     WHERE Maintenance_Status__c = 'Operational'
                     ORDER BY Name ASC)
                FROM Hostel__c
                ORDER BY Name ASC
            ];
        }
        return [
            SELECT Id, Name, Hostel_Code__c, Hostel_Type__c, Total_Capacity__c, Total_Occupied_Beds__c,
                (SELECT Id, Name, Room_Tier__c, Capacity__c, Occupied_Beds__c, Available_Beds__c
                 FROM Rooms__r
                 WHERE Maintenance_Status__c = 'Operational'
                 ORDER BY Name ASC)
            FROM Hostel__c
            WHERE Hostel_Type__c = :hostelTypeFilter
            ORDER BY Name ASC
        ];
    }

    /**
     * @description Child-to-parent relationship query fetching allotments with Student, Room, and Hostel details.
     */
    public static List<Room_Allotment__c> getAllotmentDetailsByStatus(String statusFilter) {
        return [
            SELECT Id, Name, Allotment_Date__c, Status__c, Exception_Override__c,
                   Student__r.Name, Student__r.Roll_Number__c, Student__r.Academic_Year__c,
                   Room__r.Name, Room__r.Room_Tier__c, Room__r.Hostel__r.Name
            FROM Room_Allotment__c
            WHERE Status__c = :statusFilter
            ORDER BY Allotment_Date__c DESC
            LIMIT 200
        ];
    }

    /**
     * @description Aggregate SOQL query counting allotments per Hostel using GROUP BY and bind variables.
     */
    public static List<HostelSummaryDTO> getAllotmentCountsByHostel(String statusFilter) {
        Map<Id, HostelSummaryDTO> summaryMap = new Map<Id, HostelSummaryDTO>();
        for (Hostel__c h : [SELECT Id, Name, Hostel_Type__c, Total_Rooms__c FROM Hostel__c ORDER BY Name]) {
            HostelSummaryDTO dto = new HostelSummaryDTO();
            dto.hostelId = h.Id;
            dto.hostelName = h.Name;
            dto.hostelType = h.Hostel_Type__c;
            dto.totalRooms = h.Total_Rooms__c != null ? Integer.valueOf(h.Total_Rooms__c) : 0;
            dto.activeAllotments = 0;
            summaryMap.put(h.Id, dto);
        }

        for (AggregateResult ar : [
            SELECT Room__r.Hostel__c hostelId, COUNT(Id) allotmentTotal
            FROM Room_Allotment__c
            WHERE Status__c = :statusFilter
            GROUP BY Room__r.Hostel__c
        ]) {
            Id hId = (Id) ar.get('hostelId');
            if (summaryMap.containsKey(hId)) {
                summaryMap.get(hId).activeAllotments = (Integer) ar.get('allotmentTotal');
            }
        }
        return summaryMap.values();
    }
}
