// Milestone D.6: Bulk test of inserting and updating 200 Hostel_Request__c records through active declarative Flows & Validation Rules.
Id stdRtId = Schema.SObjectType.Hostel_Request__c.getRecordTypeInfosByDeveloperName().get('Standard_Request').getRecordTypeId();
Hostel_Student__c student = [SELECT Id FROM Hostel_Student__c LIMIT 1];
Hostel__c hostel = [SELECT Id FROM Hostel__c LIMIT 1];
Group wardenQueue = [SELECT Id FROM Group WHERE Type = 'Queue' AND DeveloperName = 'Warden_Review_Queue' LIMIT 1];

List<Hostel_Request__c> bulkReqs = new List<Hostel_Request__c>();
for (Integer i = 0; i < 200; i++) {
    bulkReqs.add(new Hostel_Request__c(
        RecordTypeId = stdRtId,
        Student__c = student.Id,
        Preferred_Hostel__c = hostel.Id,
        Preferred_Room_Tier__c = 'Standard',
        Status__c = 'Draft',
        Application_Date__c = Date.today()
    ));
}
insert bulkReqs;

// Bulk update all 200 records to Submitted -> triggers Before-Save Queue Routing & After-Save 48h Scheduled Path
for (Hostel_Request__c r : bulkReqs) {
    r.Status__c = 'Submitted';
}
update bulkReqs;

Integer routedCount = [
    SELECT COUNT()
    FROM Hostel_Request__c
    WHERE Id IN :bulkReqs AND OwnerId = :wardenQueue.Id AND Status__c = 'Submitted'
];
System.debug('D.6 BULK TEST RESULT => Updated 200 records. Routed to Warden_Review_Queue = ' + routedCount + '/200');
System.assertEquals(200, routedCount, 'All 200 requests must be routed cleanly to Warden Review Queue.');

// Clean up temporary bulk test records so sample data remains clean
delete bulkReqs;
System.debug('D.6 Cleanup complete. SOQL used: ' + Limits.getQueries() + '/' + Limits.getLimitQueries() + ', DML used: ' + Limits.getDmlStatements() + '/' + Limits.getLimitDmlStatements());
