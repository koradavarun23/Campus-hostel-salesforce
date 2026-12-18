// Idempotently seeds realistic Hostel Requests and Room Allotments for LWC testing and Epic H Reports/Dashboards.
String orgSuffix = UserInfo.getOrganizationId().toLowerCase();
User uA = [SELECT Id FROM User WHERE Username = :('testusera.' + orgSuffix + '@brightpath.hostel.dev') LIMIT 1];
User uB = [SELECT Id FROM User WHERE Username = :('testuserb.' + orgSuffix + '@brightpath.hostel.dev') LIMIT 1];

Map<String, Hostel_Student__c> stuMap = new Map<String, Hostel_Student__c>();
for (Hostel_Student__c s : [SELECT Id, Roll_Number__c FROM Hostel_Student__c]) {
    stuMap.put(s.Roll_Number__c, s);
}

Map<String, Hostel__c> hostelMap = new Map<String, Hostel__c>();
for (Hostel__c h : [SELECT Id, Hostel_Code__c FROM Hostel__c]) {
    hostelMap.put(h.Hostel_Code__c, h);
}

Map<String, Room__c> roomMap = new Map<String, Room__c>();
for (Room__c r : [SELECT Id, Room_Code__c FROM Room__c]) {
    roomMap.put(r.Room_Code__c, r);
}

Id stdRt = Schema.SObjectType.Hostel_Request__c.getRecordTypeInfosByDeveloperName().get('Standard_Request').getRecordTypeId();
Id excRt = Schema.SObjectType.Hostel_Request__c.getRecordTypeInfosByDeveloperName().get('Seniority_Exception').getRecordTypeId();

if ([SELECT COUNT() FROM Room_Allotment__c] == 0) {
    List<Hostel_Request__c> reqsToInsert = new List<Hostel_Request__c>{
        // Allotted requests (will be linked to allotments below)
        new Hostel_Request__c(RecordTypeId = stdRt, Student__c = stuMap.get('BP2026-001').Id, Preferred_Hostel__c = hostelMap.get('H-NORTH-01').Id, Preferred_Room_Tier__c = 'AC', Status__c = 'Draft', Application_Date__c = Date.today().addDays(-10), OwnerId = uA.Id),
        new Hostel_Request__c(RecordTypeId = stdRt, Student__c = stuMap.get('BP2026-005').Id, Preferred_Hostel__c = hostelMap.get('H-NORTH-01').Id, Preferred_Room_Tier__c = 'Standard', Status__c = 'Draft', Application_Date__c = Date.today().addDays(-8), OwnerId = uB.Id),
        new Hostel_Request__c(RecordTypeId = stdRt, Student__c = stuMap.get('BP2026-004').Id, Preferred_Hostel__c = hostelMap.get('H-EAST-02').Id, Preferred_Room_Tier__c = 'Standard', Status__c = 'Draft', Application_Date__c = Date.today().addDays(-7), OwnerId = uB.Id),
        new Hostel_Request__c(RecordTypeId = excRt, Student__c = stuMap.get('BP2026-007').Id, Preferred_Hostel__c = hostelMap.get('H-PG-03').Id, Preferred_Room_Tier__c = 'AC', Status__c = 'Draft', Application_Date__c = Date.today().addDays(-5), Is_Exception_Request__c = true, Exception_Category__c = 'Special Merit', Exception_Justification__c = 'National research fellowship scholar requiring quiet single PG AC room.', Exception_Approved_By__c = uA.Id, OwnerId = uA.Id),
        // Active pending/review/rejected requests for LWC, Approvals, and Reports
        new Hostel_Request__c(RecordTypeId = stdRt, Student__c = stuMap.get('BP2026-006').Id, Preferred_Hostel__c = hostelMap.get('H-EAST-02').Id, Preferred_Room_Tier__c = 'AC', Status__c = 'Submitted', Application_Date__c = Date.today().addDays(-2)),
        new Hostel_Request__c(RecordTypeId = excRt, Student__c = stuMap.get('BP2026-008').Id, Preferred_Hostel__c = hostelMap.get('H-EAST-02').Id, Preferred_Room_Tier__c = 'Accessible', Status__c = 'Pending Exception Approval', Application_Date__c = Date.today().addDays(-1), Is_Exception_Request__c = true, Exception_Category__c = 'Medical', Exception_Justification__c = 'Post-surgery orthopedic recovery requires ground-floor accessible room.', OwnerId = uA.Id),
        new Hostel_Request__c(RecordTypeId = stdRt, Student__c = stuMap.get('BP2026-009').Id, Preferred_Hostel__c = hostelMap.get('H-SOUTH-04').Id, Preferred_Room_Tier__c = 'Standard', Status__c = 'Under Review', Application_Date__c = Date.today().addDays(-3), OwnerId = uB.Id),
        new Hostel_Request__c(RecordTypeId = stdRt, Student__c = stuMap.get('BP2026-010').Id, Preferred_Hostel__c = hostelMap.get('H-EAST-02').Id, Preferred_Room_Tier__c = 'Standard', Status__c = 'Rejected', Application_Date__c = Date.today().addDays(-12), OwnerId = uA.Id)
    };
    insert reqsToInsert;

    List<Room_Allotment__c> allotments = new List<Room_Allotment__c>{
        new Room_Allotment__c(Student__c = stuMap.get('BP2026-001').Id, Room__c = roomMap.get('NH-102').Id, Hostel_Request__c = reqsToInsert[0].Id, Allotment_Date__c = Date.today().addDays(-9), Status__c = 'Active'),
        new Room_Allotment__c(Student__c = stuMap.get('BP2026-005').Id, Room__c = roomMap.get('NH-101').Id, Hostel_Request__c = reqsToInsert[1].Id, Allotment_Date__c = Date.today().addDays(-7), Status__c = 'Active'),
        new Room_Allotment__c(Student__c = stuMap.get('BP2026-004').Id, Room__c = roomMap.get('EB-101').Id, Hostel_Request__c = reqsToInsert[2].Id, Allotment_Date__c = Date.today().addDays(-6), Status__c = 'Active'),
        new Room_Allotment__c(Student__c = stuMap.get('BP2026-007').Id, Room__c = roomMap.get('PG-301').Id, Hostel_Request__c = reqsToInsert[3].Id, Allotment_Date__c = Date.today().addDays(-4), Status__c = 'Active', Exception_Override__c = true)
    };
    insert allotments;
    System.debug('Seeded 8 requests and 4 active allotments.');
} else {
    System.debug('Sample allotments already present.');
}
