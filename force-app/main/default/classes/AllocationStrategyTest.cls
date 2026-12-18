/**
 * @description Tests OOP room allocation strategy hierarchy, Custom Metadata rules, and edge cases.
 */
@IsTest
private class AllocationStrategyTest {
    @IsTest
    static void testSeniorityStrategyMatchesPreferredTier() {
        Hostel__c hostel = TestDataFactory.createHostel('Boys Block A', 'TST-H1', 'Boys', true);
        List<Room__c> rooms = new List<Room__c>{
            new Room__c(Name = '101', Room_Code__c = 'TST-101', Hostel__c = hostel.Id, Capacity__c = 2, Room_Tier__c = 'Standard', Maintenance_Status__c = 'Operational'),
            new Room__c(Name = '102', Room_Code__c = 'TST-102', Hostel__c = hostel.Id, Capacity__c = 2, Room_Tier__c = 'AC', Maintenance_Status__c = 'Operational'),
            new Room__c(Name = '103', Room_Code__c = 'TST-103', Hostel__c = hostel.Id, Capacity__c = 2, Room_Tier__c = 'AC', Maintenance_Status__c = 'Under Maintenance')
        };
        insert rooms;

        Hostel_Student__c seniorMale = TestDataFactory.createStudents(1, 'Male', '4th Year', 450, true)[0];
        Hostel_Request__c req = TestDataFactory.createRequest(seniorMale.Id, hostel.Id, 'AC', false, null, null, true);

        req = [SELECT Id, Is_Exception_Request__c, Preferred_Room_Tier__c, Seniority_Score__c FROM Hostel_Request__c WHERE Id = :req.Id];
        List<Room__c> candidates = [
            SELECT Id, Name, Room_Tier__c, Capacity__c, Available_Beds__c, Maintenance_Status__c, Hostel__r.Hostel_Type__c
            FROM Room__c WHERE Hostel__c = :hostel.Id
        ];

        IRoomAllocationStrategy strategy = AllocationStrategyFactory.getStrategy(req);
        System.assertEquals('SeniorityAllocationStrategy', strategy.getStrategyName());

        Room__c chosen = strategy.selectBestRoom(req, seniorMale, candidates);
        System.assertNotEquals(null, chosen, 'Operational AC room should be selected for high-seniority student.');
        System.assertEquals('102', chosen.Name);
    }

    @IsTest
    static void testSeniorityStrategyRejectsIncompatibleGender() {
        Hostel__c boysHostel = TestDataFactory.createHostel('Boys Only', 'TST-H2', 'Boys', true);
        TestDataFactory.createRooms(boysHostel.Id, 1, 2, 'Standard', true);

        Hostel_Student__c femaleStu = TestDataFactory.createStudents(1, 'Female', 'Postgraduate', 500, true)[0];
        Hostel_Request__c req = TestDataFactory.createRequest(femaleStu.Id, boysHostel.Id, 'Standard', false, null, null, true);
        req = [SELECT Id, Is_Exception_Request__c, Preferred_Room_Tier__c, Seniority_Score__c FROM Hostel_Request__c WHERE Id = :req.Id];

        List<Room__c> candidates = [
            SELECT Id, Name, Room_Tier__c, Capacity__c, Available_Beds__c, Maintenance_Status__c, Hostel__r.Hostel_Type__c
            FROM Room__c WHERE Hostel__c = :boysHostel.Id
        ];

        Room__c chosen = AllocationStrategyFactory.getStrategy(req).selectBestRoom(req, femaleStu, candidates);
        System.assertEquals(null, chosen, 'Female student must not match a Boys hostel under standard seniority rules.');
    }

    @IsTest
    static void testExceptionStrategyPrioritizesAccessibleAndAllowsOverride() {
        Hostel__c coEd = TestDataFactory.createHostel('PG Co-Ed', 'TST-H3', 'Co-Ed', true);
        List<Room__c> rooms = new List<Room__c>{
            new Room__c(Name = '201', Room_Code__c = 'TST-201', Hostel__c = coEd.Id, Capacity__c = 1, Room_Tier__c = 'Standard', Maintenance_Status__c = 'Operational'),
            new Room__c(Name = '202', Room_Code__c = 'TST-202', Hostel__c = coEd.Id, Capacity__c = 1, Room_Tier__c = 'Accessible', Maintenance_Status__c = 'Operational')
        };
        insert rooms;

        List<Hostel_Student__c> students = TestDataFactory.createStudents(2, 'Female', '1st Year', 50, true);
        // Occupy room 202 so 0 available beds remain, testing custom metadata Allow_Exception_Override__c fallback
        insert new Room_Allotment__c(Student__c = students[0].Id, Room__c = rooms[1].Id, Allotment_Date__c = Date.today(), Status__c = 'Active');

        Hostel_Request__c excReq = TestDataFactory.createRequest(
            students[1].Id,
            coEd.Id,
            'Standard',
            true,
            'Medical',
            'Documented orthopedic mobility restriction requiring accessible ground-floor room.',
            true
        );
        excReq = [
            SELECT Id, Is_Exception_Request__c, Preferred_Room_Tier__c, Exception_Category__c, Exception_Justification__c, Seniority_Score__c
            FROM Hostel_Request__c WHERE Id = :excReq.Id
        ];

        List<Room__c> candidates = [
            SELECT Id, Name, Room_Tier__c, Capacity__c, Available_Beds__c, Maintenance_Status__c, Hostel__r.Hostel_Type__c
            FROM Room__c WHERE Hostel__c = :coEd.Id
        ];

        IRoomAllocationStrategy strategy = AllocationStrategyFactory.getStrategy(excReq);
        System.assertEquals('ExceptionAllocationStrategy', strategy.getStrategyName());

        Room__c selected = strategy.selectBestRoom(excReq, students[1], candidates);
        System.assertEquals('201', selected.Name, 'Should prefer open operational room first before overbooking.');

        // Test overbooking override when all rooms are full
        insert new Room_Allotment__c(Student__c = students[1].Id, Room__c = rooms[0].Id, Allotment_Date__c = Date.today(), Status__c = 'Active');
        candidates = [
            SELECT Id, Name, Room_Tier__c, Capacity__c, Available_Beds__c, Maintenance_Status__c, Hostel__r.Hostel_Type__c
            FROM Room__c WHERE Hostel__c = :coEd.Id
        ];
        HostelConfigService.mockConfig = new Hostel_Rule_Config__mdt(
            Max_Room_Capacity__c = 4,
            Min_Seniority_Score__c = 30,
            Request_Expiry_Days__c = 30,
            Batch_Chunk_Size__c = 200,
            Allow_Exception_Override__c = true
        );
        Room__c overrideRoom = strategy.selectBestRoom(excReq, students[1], candidates);
        System.assertEquals('202', overrideRoom.Name, 'Exception override should prioritize Accessible room even when full.');
        HostelConfigService.mockConfig = null;
    }

    @IsTest
    static void testExceptionStrategyNullChecks() {
        Hostel_Request__c blankExc = new Hostel_Request__c(Is_Exception_Request__c = true);
        IRoomAllocationStrategy strategy = AllocationStrategyFactory.getStrategy(blankExc);
        System.assertEquals(null, strategy.selectBestRoom(blankExc, null, new List<Room__c>()));
        System.assertEquals(false, BaseAllocationStrategy.isGenderCompatible('Boys', 'Female'));
        System.assertEquals(false, BaseAllocationStrategy.isGenderCompatible('Girls', 'Male'));
        System.assertEquals(false, BaseAllocationStrategy.isGenderCompatible('Unknown', 'Male'));
        HostelConfigService.forceFallback = true;
        System.assertEquals('Fallback_Defaults', HostelConfigService.getRuleConfig().DeveloperName);
        HostelConfigService.forceFallback = false;
    }
}
