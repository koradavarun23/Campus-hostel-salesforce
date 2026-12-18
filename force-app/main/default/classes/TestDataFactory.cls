/**
 * @description Centralized @IsTest data builder creating Hostels, Rooms, Students, Requests, Allotments, and Test Users.
 */
@IsTest
public class TestDataFactory {
    public static Hostel__c createHostel(String name, String code, String hostelType, Boolean doInsert) {
        Hostel__c h = new Hostel__c(
            Name = name,
            Hostel_Code__c = code,
            Hostel_Type__c = hostelType,
            Location__c = 'Central Campus',
            Warden_Email__c = 'warden@brightpath.edu'
        );
        if (doInsert) {
            insert h;
        }
        return h;
    }

    public static List<Room__c> createRooms(Id hostelId, Integer count, Integer capacity, String tier, Boolean doInsert) {
        List<Room__c> rooms = new List<Room__c>();
        for (Integer i = 1; i <= count; i++) {
            rooms.add(new Room__c(
                Name = 'R-' + i,
                Room_Code__c = String.valueOf(hostelId).right(6) + '-R' + i,
                Hostel__c = hostelId,
                Floor__c = 1,
                Capacity__c = capacity,
                Room_Tier__c = tier,
                Maintenance_Status__c = 'Operational'
            ));
        }
        if (doInsert) {
            insert rooms;
        }
        return rooms;
    }

    public static List<Hostel_Student__c> createStudents(Integer count, String gender, String academicYear, Integer distanceKm, Boolean doInsert) {
        List<Hostel_Student__c> students = new List<Hostel_Student__c>();
        String salt = String.valueOf(Math.abs(Crypto.getRandomInteger())).left(6);
        for (Integer i = 1; i <= count; i++) {
            students.add(new Hostel_Student__c(
                Name = 'Test Student ' + salt + '-' + i,
                Roll_Number__c = 'TST-' + salt + '-' + i,
                Email__c = 'student.' + salt + '.' + i + '@test.brightpath.edu',
                Gender__c = gender,
                Academic_Year__c = academicYear,
                Department__c = 'Computer Science',
                Distance_From_Campus_km__c = distanceKm,
                Guardian_Phone__c = '999999000' + Math.mod(i, 10)
            ));
        }
        if (doInsert) {
            insert students;
        }
        return students;
    }

    public static Hostel_Request__c createRequest(Id studentId, Id hostelId, String tier, Boolean isException, String category, String justification, Boolean doInsert) {
        String rtDevName = isException ? 'Seniority_Exception' : 'Standard_Request';
        Id rtId = Schema.SObjectType.Hostel_Request__c.getRecordTypeInfosByDeveloperName().get(rtDevName).getRecordTypeId();
        Hostel_Request__c req = new Hostel_Request__c(
            RecordTypeId = rtId,
            Student__c = studentId,
            Preferred_Hostel__c = hostelId,
            Preferred_Room_Tier__c = tier,
            Status__c = 'Draft',
            Application_Date__c = Date.today()
        );
        if (isException) {
            req.Is_Exception_Request__c = true;
            req.Exception_Category__c = category;
            req.Exception_Justification__c = justification;
        }
        if (doInsert) {
            insert req;
        }
        return req;
    }

    public static User createPlatformTestUser(String aliasPrefix, String roleDevName, String permSetName) {
        Profile p = [SELECT Id FROM Profile WHERE Name = 'Standard Platform User' LIMIT 1];
        UserRole r = [SELECT Id FROM UserRole WHERE DeveloperName = :roleDevName LIMIT 1];
        String uniqueKey = aliasPrefix + String.valueOf(Math.abs(Crypto.getRandomInteger())).left(5);

        User u = new User(
            FirstName = 'Test',
            LastName = aliasPrefix,
            Alias = aliasPrefix.left(8),
            Email = uniqueKey + '@test.brightpath.edu',
            Username = uniqueKey + '@test.brightpath.edu',
            ProfileId = p.Id,
            UserRoleId = r.Id,
            TimeZoneSidKey = 'Asia/Kolkata',
            LocaleSidKey = 'en_IN',
            EmailEncodingKey = 'UTF-8',
            LanguageLocaleKey = 'en_US',
            UserPermissionsSFContentUser = false,
            IsActive = true
        );
        insert u;

        if (String.isNotBlank(permSetName)) {
            PermissionSet ps = [SELECT Id FROM PermissionSet WHERE Name = :permSetName LIMIT 1];
            insert new PermissionSetAssignment(AssigneeId = u.Id, PermissionSetId = ps.Id);
        }
        return u;
    }
}
