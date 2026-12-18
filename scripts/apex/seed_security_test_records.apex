// Seeds sample Hostel_Request__c records owned by Test User B and Test User C for Epic C security proofs.
String orgSuffix = UserInfo.getOrganizationId().toLowerCase();
User uB = [SELECT Id FROM User WHERE Username = :('testuserb.' + orgSuffix + '@brightpath.hostel.dev') LIMIT 1];
User uC = [SELECT Id FROM User WHERE Username = :('testuserc.' + orgSuffix + '@brightpath.hostel.dev') LIMIT 1];

Hostel_Student__c stu1 = [SELECT Id, Name, OwnerId FROM Hostel_Student__c WHERE Roll_Number__c = 'BP2026-003' LIMIT 1];
Hostel_Student__c stu2 = [SELECT Id, Name FROM Hostel_Student__c WHERE Roll_Number__c = 'BP2026-002' LIMIT 1];
Hostel__c hNorth = [SELECT Id FROM Hostel__c WHERE Hostel_Code__c = 'H-NORTH-01' LIMIT 1];
Hostel__c hEast = [SELECT Id FROM Hostel__c WHERE Hostel_Code__c = 'H-EAST-02' LIMIT 1];

// Ensure Test User C owns one Student record (BP2026-003) so User C can open it and prove Guardian_Phone__c FLS is hidden.
if (stu1.OwnerId != uC.Id) {
    stu1.OwnerId = uC.Id;
    update stu1;
}

Id stdRtId = Schema.SObjectType.Hostel_Request__c.getRecordTypeInfosByDeveloperName().get('Standard_Request').getRecordTypeId();

List<Hostel_Request__c> existing = [SELECT Id, Name, OwnerId FROM Hostel_Request__c];
if (existing.isEmpty()) {
    Hostel_Request__c reqByStaff = new Hostel_Request__c(
        RecordTypeId = stdRtId,
        Student__c = stu1.Id,
        Preferred_Hostel__c = hNorth.Id,
        Preferred_Room_Tier__c = 'Standard',
        Status__c = 'Draft',
        Application_Date__c = Date.today(),
        OwnerId = uC.Id
    );
    Hostel_Request__c reqByWarden = new Hostel_Request__c(
        RecordTypeId = stdRtId,
        Student__c = stu2.Id,
        Preferred_Hostel__c = hEast.Id,
        Preferred_Room_Tier__c = 'AC',
        Status__c = 'Draft',
        Application_Date__c = Date.today(),
        OwnerId = uB.Id
    );
    insert new List<Hostel_Request__c>{ reqByStaff, reqByWarden };
    System.debug('Seeded Staff Request ID=' + reqByStaff.Id + ' | Warden Private Request ID=' + reqByWarden.Id);
} else {
    System.debug('Existing requests found: ' + existing.size());
}

for (Hostel_Request__c r : [SELECT Id, Name, Owner.Name, Status__c FROM Hostel_Request__c ORDER BY CreatedDate ASC]) {
    System.debug('REQ => ' + r.Name + ' (' + r.Id + ') Owner=' + r.Owner.Name + ' Status=' + r.Status__c);
}
System.debug('Student owned by User C => ' + stu1.Name + ' (' + stu1.Id + ')');
