/**
 * @description Custom Apex REST API exposing live operational hostel room availability for external campus portals.
 */
@RestResource(urlMapping='/v1/hostel/availability/*')
global with sharing class HostelAvailabilityRest {
    global class RoomAvailabilityDTO {
        public String roomCode;
        public String roomNumber;
        public String roomTier;
        public Integer capacity;
        public Integer availableBeds;
    }

    global class HostelAvailabilityResponse {
        public String hostelCode;
        public String hostelName;
        public String hostelType;
        public Integer totalAvailableBeds;
        public List<RoomAvailabilityDTO> openRooms;
    }

    /**
     * @description GET /services/apexrest/v1/hostel/availability/{hostelCode} (or all hostels when omitted).
     */
    @HttpGet
    global static List<HostelAvailabilityResponse> getAvailability() {
        RestRequest req = RestContext.request;
        String codeParam = req != null && req.requestURI != null
            ? req.requestURI.substringAfterLast('/')
            : '';

        List<Hostel__c> hostels;
        if (String.isNotBlank(codeParam) && codeParam != 'availability') {
            hostels = [
                SELECT Id, Name, Hostel_Code__c, Hostel_Type__c,
                    (SELECT Room_Code__c, Name, Room_Tier__c, Capacity__c, Available_Beds__c
                     FROM Rooms__r
                     WHERE Maintenance_Status__c = 'Operational' AND Available_Beds__c > 0
                     ORDER BY Name ASC)
                FROM Hostel__c
                WHERE Hostel_Code__c = :codeParam
                ORDER BY Name ASC
            ];
        } else {
            hostels = [
                SELECT Id, Name, Hostel_Code__c, Hostel_Type__c,
                    (SELECT Room_Code__c, Name, Room_Tier__c, Capacity__c, Available_Beds__c
                     FROM Rooms__r
                     WHERE Maintenance_Status__c = 'Operational' AND Available_Beds__c > 0
                     ORDER BY Name ASC)
                FROM Hostel__c
                ORDER BY Name ASC
            ];
        }

        List<HostelAvailabilityResponse> results = new List<HostelAvailabilityResponse>();
        for (Hostel__c h : hostels) {
            HostelAvailabilityResponse item = new HostelAvailabilityResponse();
            item.hostelCode = h.Hostel_Code__c;
            item.hostelName = h.Name;
            item.hostelType = h.Hostel_Type__c;
            item.openRooms = new List<RoomAvailabilityDTO>();
            Integer totalAvail = 0;

            for (Room__c r : h.Rooms__r) {
                RoomAvailabilityDTO dto = new RoomAvailabilityDTO();
                dto.roomCode = r.Room_Code__c;
                dto.roomNumber = r.Name;
                dto.roomTier = r.Room_Tier__c;
                dto.capacity = r.Capacity__c != null ? Integer.valueOf(r.Capacity__c) : 0;
                dto.availableBeds = r.Available_Beds__c != null ? Integer.valueOf(r.Available_Beds__c) : 0;
                totalAvail += dto.availableBeds;
                item.openRooms.add(dto);
            }
            item.totalAvailableBeds = totalAvail;
            results.add(item);
        }
        return results;
    }
}
