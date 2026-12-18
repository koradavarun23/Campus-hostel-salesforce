/**
 * @description Tests RoomAllotmentTrigger bulkification (200 records), capacity/gender errors, occupancy sync, custom setting toggle, and System.runAs.
 */
@IsTest
private class RoomAllotmentTriggerTest {
    @IsTest
    static void testBulk200AllotmentsAndHostelOccupancySync() {
        Hostel__c hostel = TestDataFactory.createHostel('Mega North Block', 'BULK-H1', 'Co-Ed', true);
        List<Room__c> rooms = TestDataFactory.createRooms(hostel.Id, 50, 4, 'Standard', true);
        List<Hostel_Student__c> students = TestDataFactory.createStudents(200, 'Male', '3rd Year', 250, true);

        List<Room_Allotment__c> bulkAllotments = new List<Room_Allotment__c>();
        for (Integer i = 0; i < 200; i++) {
            Room__c targetRoom = rooms[i / 4];
            bulkAllotments.add(new Room_Allotment__c(
                Student__c = students[i].Id,
                Room__c = targetRoom.Id,
                Allotment_Date__c = Date.today(),
                Status__c = 'Active'
            ));
        }

        Test.startTest();
        insert bulkAllotments;
        Test.stopTest();

        Hostel__c updatedHostel = [SELECT Total_Occupied_Beds__c, Total_Capacity__c FROM Hostel__c WHERE Id = :hostel.Id];
        System.assertEquals(200, updatedHostel.Total_Occupied_Beds__c, 'All 200 active allotments must roll up to Hostel Total Occupied Beds.');
        System.assertEquals(200, updatedHostel.Total_Capacity__c);
    }

    @IsTest
    static void testNegativeOverCapacityMaintenanceAndGenderBlocks() {
        Hostel__c boysHostel = TestDataFactory.createHostel('Boys Wing', 'NEG-H1', 'Boys', true);
        List<Room__c> rooms = new List<Room__c>{
            new Room__c(Name = 'B-101', Room_Code__c = 'NEG-101', Hostel__c = boysHostel.Id, Capacity__c = 1, Room_Tier__c = 'Standard', Maintenance_Status__c = 'Operational'),
            new Room__c(Name = 'B-102', Room_Code__c = 'NEG-102', Hostel__c = boysHostel.Id, Capacity__c = 2, Room_Tier__c = 'Standard', Maintenance_Status__c = 'Under Maintenance')
        };
        insert rooms;

        List<Hostel_Student__c> males = TestDataFactory.createStudents(2, 'Male', '2nd Year', 100, true);
        Hostel_Student__c female = TestDataFactory.createStudents(1, 'Female', '2nd Year', 100, true)[0];

        insert new Room_Allotment__c(Student__c = males[0].Id, Room__c = rooms[0].Id, Allotment_Date__c = Date.today(), Status__c = 'Active');

        // Disable Admin bypass permission during negative validation checks
        RoomAllotmentTriggerHandler.bypassPermissionOverride = false;

        // Negative 1: Exceed capacity
        Room_Allotment__c overCap = new Room_Allotment__c(Student__c = males[1].Id, Room__c = rooms[0].Id, Allotment_Date__c = Date.today(), Status__c = 'Active');
        Database.SaveResult srCap = Database.insert(overCap, false);
        System.assertEquals(false, srCap.isSuccess(), 'Inserting into a full room must be blocked.');
        System.assert(srCap.getErrors()[0].getMessage().contains('full capacity'));

        // Negative 2: Maintenance room
        Room_Allotment__c maintAllot = new Room_Allotment__c(Student__c = males[1].Id, Room__c = rooms[1].Id, Allotment_Date__c = Date.today(), Status__c = 'Active');
        Database.SaveResult srMaint = Database.insert(maintAllot, false);
        System.assertEquals(false, srMaint.isSuccess(), 'Under Maintenance room must reject allotments.');

        // Negative 3: Gender mismatch
        Room__c openRoom = new Room__c(Name = 'B-103', Room_Code__c = 'NEG-103', Hostel__c = boysHostel.Id, Capacity__c = 2, Room_Tier__c = 'Standard', Maintenance_Status__c = 'Operational');
        insert openRoom;
        Room_Allotment__c genderAllot = new Room_Allotment__c(Student__c = female.Id, Room__c = openRoom.Id, Allotment_Date__c = Date.today(), Status__c = 'Active');
        Database.SaveResult srGen = Database.insert(genderAllot, false);
        System.assertEquals(false, srGen.isSuccess(), 'Female student must be blocked from Boys hostel.');
        RoomAllotmentTriggerHandler.bypassPermissionOverride = null;
    }

    @IsTest
    static void testVacateDeleteUndeleteAndAutomationSwitch() {
        Hostel__c hostel = TestDataFactory.createHostel('Sync Hostel', 'SYNC-H1', 'Co-Ed', true);
        Room__c room = TestDataFactory.createRooms(hostel.Id, 1, 2, 'Standard', true)[0];
        Hostel_Student__c stu = TestDataFactory.createStudents(1, 'Male', '4th Year', 300, true)[0];
        Hostel_Request__c req = TestDataFactory.createRequest(stu.Id, hostel.Id, 'Standard', false, null, null, true);

        Room_Allotment__c allot = new Room_Allotment__c(
            Student__c = stu.Id,
            Room__c = room.Id,
            Hostel_Request__c = req.Id,
            Allotment_Date__c = Date.today(),
            Status__c = 'Active'
        );
        insert allot;

        System.assertEquals('Allotted', [SELECT Status__c FROM Hostel_Request__c WHERE Id = :req.Id].Status__c);
        System.assertEquals(1, [SELECT Total_Occupied_Beds__c FROM Hostel__c WHERE Id = :hostel.Id].Total_Occupied_Beds__c);

        // Vacate -> occupied beds drops to 0
        update new Room_Allotment__c(Id = allot.Id, Status__c = 'Vacated');
        System.assertEquals(0, [SELECT Total_Occupied_Beds__c FROM Hostel__c WHERE Id = :hostel.Id].Total_Occupied_Beds__c);

        // Re-activate, then delete & undelete (reset recursion guard for subsequent DML in same test transaction)
        TriggerControl.reset();
        update new Room_Allotment__c(Id = allot.Id, Status__c = 'Active');
        System.assertEquals(1, [SELECT Total_Occupied_Beds__c FROM Hostel__c WHERE Id = :hostel.Id].Total_Occupied_Beds__c);

        delete allot;
        System.assertEquals(0, [SELECT Total_Occupied_Beds__c FROM Hostel__c WHERE Id = :hostel.Id].Total_Occupied_Beds__c);

        undelete allot;
        System.assertEquals(1, [SELECT Total_Occupied_Beds__c FROM Hostel__c WHERE Id = :hostel.Id].Total_Occupied_Beds__c);

        // Verify Automation_Switch__c kill switch skips trigger logic
        insert new Automation_Switch__c(SetupOwnerId = UserInfo.getOrganizationId(), Disable_Triggers__c = true);
        update new Room_Allotment__c(Id = allot.Id, Status__c = 'Cancelled');
        // Total_Occupied_Beds__c stays 1 because trigger was disabled by custom setting
        System.assertEquals(1, [SELECT Total_Occupied_Beds__c FROM Hostel__c WHERE Id = :hostel.Id].Total_Occupied_Beds__c);
    }

    @IsTest
    static void testRestrictedStaffCannotCreateAllotmentViaRunAs() {
        User staffUser;
        System.runAs(new User(Id = UserInfo.getUserId())) {
            staffUser = TestDataFactory.createPlatformTestUser('staffrun', 'Hostel_Staff', 'Hostel_Staff_Intake_PS');
        }

        Hostel__c hostel = TestDataFactory.createHostel('RunAs Hostel', 'RUN-H1', 'Co-Ed', true);
        TestDataFactory.createRooms(hostel.Id, 1, 2, 'Standard', true);

        System.runAs(staffUser) {
            // Staff user creates their own student intake (omitting FLS-hidden Guardian_Phone__c) and submits a Hostel_Request__c
            Hostel_Student__c stu = new Hostel_Student__c(
                Name = 'Staff Intake Student',
                Roll_Number__c = 'STF-RUN-001',
                Email__c = 'stfrun001@test.brightpath.edu',
                Gender__c = 'Female',
                Academic_Year__c = '1st Year',
                Department__c = 'Computer Science',
                Distance_From_Campus_km__c = 120
            );
            insert stu;
            Hostel_Request__c staffReq = TestDataFactory.createRequest(stu.Id, hostel.Id, 'Standard', false, null, null, true);
            System.assertNotEquals(null, staffReq.Id);
            // Staff user has FLS hidden on Guardian_Phone__c and Create=false on Room_Allotment__c
            System.assertEquals(false, Schema.SObjectType.Room_Allotment__c.isCreateable(), 'Front desk staff must not have create permission on Room_Allotment__c.');
            System.assertEquals(false, Schema.SObjectType.Hostel_Student__c.fields.Guardian_Phone__c.isAccessible(), 'Guardian Phone must be FLS hidden for Front Desk Staff.');
        }
    }
}
