/**
 * @description Tests HostelRoomController methods powering the availableRoomsFinder LWC.
 */
@IsTest
private class HostelRoomControllerTest {
    @IsTest
    static void testGetAvailableRoomsAndAllotSuccess() {
        Hostel__c hostel = TestDataFactory.createHostel('LWC Hostel', 'LWC-H1', 'Boys', true);
        List<Room__c> rooms = TestDataFactory.createRooms(hostel.Id, 2, 2, 'AC', true);
        Hostel_Student__c stu = TestDataFactory.createStudents(1, 'Male', '4th Year', 420, true)[0];
        Hostel_Request__c req = TestDataFactory.createRequest(stu.Id, hostel.Id, 'AC', false, null, null, true);

        // Standalone home page call (null requestId) + filtered request call
        List<HostelRoomController.RoomWrapper> allRooms = HostelRoomController.getAvailableRooms(null, 'All');
        System.assertEquals(2, allRooms.size());

        List<HostelRoomController.RoomWrapper> filteredRooms = HostelRoomController.getAvailableRooms(req.Id, 'AC');
        System.assertEquals(2, filteredRooms.size());
        System.assertEquals(true, filteredRooms[0].isRecommended);
        System.assertEquals(true, filteredRooms[0].canAllot);

        Test.startTest();
        Id allotId = HostelRoomController.allotRoomToRequest(req.Id, rooms[0].Id);
        Test.stopTest();

        System.assertNotEquals(null, allotId);
        System.assertEquals('Allotted', [SELECT Status__c FROM Hostel_Request__c WHERE Id = :req.Id].Status__c);

        // Re-allotting already allotted request must raise AuraHandledException
        Boolean threw = false;
        try {
            HostelRoomController.allotRoomToRequest(req.Id, rooms[1].Id);
        } catch (AuraHandledException ex) {
            threw = true;
        }
        System.assertEquals(true, threw, 'Already allotted request must throw AuraHandledException.');
    }

    @IsTest
    static void testAllotValidationAndCampusWideFilter() {
        Hostel__c hostel = TestDataFactory.createHostel('LWC Hostel 2', 'LWC-H2', 'Co-Ed', true);
        TestDataFactory.createRooms(hostel.Id, 1, 2, 'Accessible', true);

        List<HostelRoomController.RoomWrapper> tierRooms = HostelRoomController.getAvailableRooms(null, 'Accessible');
        System.assertEquals(1, tierRooms.size());

        Boolean threwMissing = false;
        try {
            HostelRoomController.allotRoomToRequest(null, null);
        } catch (AuraHandledException ex) {
            threwMissing = true;
        }
        System.assertEquals(true, threwMissing);
    }
}
