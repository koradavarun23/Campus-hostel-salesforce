/**
 * @description Tests Batchable/Schedulable WaitlistExpiryBatch, Queueable notifications, SOQL Analytics Service, and Apex REST API.
 */
@IsTest
private class HostelAsyncAndRestTest {
    @IsTest
    static void testWaitlistExpiryBatchAndSchedulable() {
        Hostel__c hostel = TestDataFactory.createHostel('Expiry Hostel', 'EXP-H1', 'Co-Ed', true);
        Hostel_Student__c stu = TestDataFactory.createStudents(1, 'Male', '1st Year', 100, true)[0];

        Hostel_Request__c staleReq = TestDataFactory.createRequest(stu.Id, hostel.Id, 'Standard', false, null, null, false);
        staleReq.Status__c = 'Submitted';
        staleReq.Application_Date__c = Date.today().addDays(-45);
        insert staleReq;

        Hostel_Request__c freshReq = TestDataFactory.createRequest(stu.Id, hostel.Id, 'Standard', false, null, null, false);
        freshReq.Status__c = 'Submitted';
        freshReq.Application_Date__c = Date.today();
        insert freshReq;

        Test.startTest();
        WaitlistExpiryBatch job = new WaitlistExpiryBatch();
        job.execute(null);
        Test.stopTest();

        System.assertEquals('Expired', [SELECT Status__c FROM Hostel_Request__c WHERE Id = :staleReq.Id].Status__c);
        System.assertEquals('Submitted', [SELECT Status__c FROM Hostel_Request__c WHERE Id = :freshReq.Id].Status__c);

        // Verify Custom Metadata & Custom Setting fallback branches
        Hostel_Rule_Config__mdt cfg = HostelConfigService.getRuleConfig();
        System.assertNotEquals(null, cfg);
        System.assertEquals(false, HostelConfigService.areTriggersDisabled());
        System.assertEquals(false, HostelConfigService.areNotificationsDisabled());
        TriggerControl.reset();
    }

    @IsTest
    static void testQueueableAnalyticsAndRestEndpoint() {
        Hostel__c hostel = TestDataFactory.createHostel('REST Hostel', 'REST-H1', 'Co-Ed', true);
        List<Room__c> rooms = TestDataFactory.createRooms(hostel.Id, 2, 2, 'AC', true);
        Hostel_Student__c stu = TestDataFactory.createStudents(1, 'Female', 'Postgraduate', 500, true)[0];
        Hostel_Request__c req = TestDataFactory.createRequest(stu.Id, hostel.Id, 'AC', false, null, null, true);

        Test.startTest();
        Room_Allotment__c allot = new Room_Allotment__c(
            Student__c = stu.Id,
            Room__c = rooms[0].Id,
            Hostel_Request__c = req.Id,
            Allotment_Date__c = Date.today(),
            Status__c = 'Active'
        );
        insert allot;
        Test.stopTest();

        // Queueable should have created a check-in task on the request
        List<Task> tasks = [SELECT Subject FROM Task WHERE WhatId = :req.Id];
        System.assertEquals(1, tasks.size(), 'AllotmentNotificationQueueable should create 1 follow-up task.');

        // SOQL Service checks
        System.assertEquals(1, HostelAnalyticsService.getHostelsWithOperationalRooms('Co-Ed').size());
        System.assertEquals(1, HostelAnalyticsService.getHostelsWithOperationalRooms(null).size());
        System.assertEquals(1, HostelAnalyticsService.getAllotmentDetailsByStatus('Active').size());
        List<HostelAnalyticsService.HostelSummaryDTO> counts = HostelAnalyticsService.getAllotmentCountsByHostel('Active');
        System.assertEquals(1, counts[0].activeAllotments);

        // REST API GET with specific code
        RestRequest restReq = new RestRequest();
        restReq.requestURI = '/services/apexrest/v1/hostel/availability/REST-H1';
        restReq.httpMethod = 'GET';
        RestContext.request = restReq;
        RestContext.response = new RestResponse();

        List<HostelAvailabilityRest.HostelAvailabilityResponse> respList = HostelAvailabilityRest.getAvailability();
        System.assertEquals(1, respList.size());
        System.assertEquals(3, respList[0].totalAvailableBeds, '4 total beds minus 1 occupied = 3 open beds.');

        // REST API GET all hostels
        restReq.requestURI = '/services/apexrest/v1/hostel/availability';
        List<HostelAvailabilityRest.HostelAvailabilityResponse> allResp = HostelAvailabilityRest.getAvailability();
        System.assertEquals(1, allResp.size());
    }
}
