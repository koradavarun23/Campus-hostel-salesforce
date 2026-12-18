// Idempotent setup for Epic C personas, Permission Set assignments, Public Group, and Queue members.
String orgSuffix = UserInfo.getOrganizationId().toLowerCase();

Map<String, Id> profileMap = new Map<String, Id>();
for (Profile p : [SELECT Id, Name FROM Profile WHERE Name IN ('Standard User', 'Standard Platform User')]) {
    profileMap.put(p.Name, p.Id);
}

Map<String, Id> roleMap = new Map<String, Id>();
for (UserRole r : [SELECT Id, DeveloperName FROM UserRole WHERE DeveloperName IN ('Chief_Warden', 'Hostel_Warden', 'Hostel_Staff')]) {
    roleMap.put(r.DeveloperName, r.Id);
}

String uNameA = 'testusera.' + orgSuffix + '@brightpath.hostel.dev';
String uNameB = 'testuserb.' + orgSuffix + '@brightpath.hostel.dev';
String uNameC = 'testuserc.' + orgSuffix + '@brightpath.hostel.dev';

Map<String, User> existingUsers = new Map<String, User>();
for (User u : [SELECT Id, Username FROM User WHERE Username IN :new List<String>{ uNameA, uNameB, uNameC }]) {
    existingUsers.put(u.Username, u);
}

List<User> toInsert = new List<User>();
if (!existingUsers.containsKey(uNameA)) {
    toInsert.add(new User(
        FirstName = 'Test User A',
        LastName = 'Chief Warden',
        Alias = 'tusera',
        Email = 'koradavarun170+testa@gmail.com',
        Username = uNameA,
        ProfileId = profileMap.get('Standard User'),
        UserRoleId = roleMap.get('Chief_Warden'),
        TimeZoneSidKey = 'Asia/Kolkata',
        LocaleSidKey = 'en_IN',
        EmailEncodingKey = 'UTF-8',
        LanguageLocaleKey = 'en_US',
        UserPermissionsSFContentUser = false,
        IsActive = true
    ));
}
if (!existingUsers.containsKey(uNameB)) {
    toInsert.add(new User(
        FirstName = 'Test User B',
        LastName = 'Hostel Warden',
        Alias = 'tuserb',
        Email = 'koradavarun170+testb@gmail.com',
        Username = uNameB,
        ProfileId = profileMap.get('Standard Platform User'),
        UserRoleId = roleMap.get('Hostel_Warden'),
        TimeZoneSidKey = 'Asia/Kolkata',
        LocaleSidKey = 'en_IN',
        EmailEncodingKey = 'UTF-8',
        LanguageLocaleKey = 'en_US',
        UserPermissionsSFContentUser = false,
        IsActive = true
    ));
}
if (!existingUsers.containsKey(uNameC)) {
    toInsert.add(new User(
        FirstName = 'Test User C',
        LastName = 'Hostel Staff',
        Alias = 'tuserc',
        Email = 'koradavarun170+testc@gmail.com',
        Username = uNameC,
        ProfileId = profileMap.get('Standard Platform User'),
        UserRoleId = roleMap.get('Hostel_Staff'),
        TimeZoneSidKey = 'Asia/Kolkata',
        LocaleSidKey = 'en_IN',
        EmailEncodingKey = 'UTF-8',
        LanguageLocaleKey = 'en_US',
        UserPermissionsSFContentUser = false,
        IsActive = true
    ));
}
if (!toInsert.isEmpty()) {
    insert toInsert;
}

Map<String, User> usersByName = new Map<String, User>();
for (User u : [SELECT Id, Username, Name FROM User WHERE Username IN :new List<String>{ uNameA, uNameB, uNameC }]) {
    usersByName.put(u.Username, u);
}

Map<String, Id> psMap = new Map<String, Id>();
for (PermissionSet ps : [SELECT Id, Name FROM PermissionSet WHERE Name IN ('Hostel_Senior_Admin_PS', 'Hostel_Staff_Intake_PS')]) {
    psMap.put(ps.Name, ps.Id);
}
PermissionSetGroup wardenPsg = [SELECT Id FROM PermissionSetGroup WHERE DeveloperName = 'Warden_PSG' LIMIT 1];

Set<Id> userIds = new Set<Id>{
    usersByName.get(uNameA).Id,
    usersByName.get(uNameB).Id,
    usersByName.get(uNameC).Id
};
Set<String> existingAssignments = new Set<String>();
for (PermissionSetAssignment psa : [SELECT AssigneeId, PermissionSetId, PermissionSetGroupId FROM PermissionSetAssignment WHERE AssigneeId IN :userIds]) {
    if (psa.PermissionSetGroupId != null) {
        existingAssignments.add(psa.AssigneeId + ':' + psa.PermissionSetGroupId);
    } else {
        existingAssignments.add(psa.AssigneeId + ':' + psa.PermissionSetId);
    }
}

List<PermissionSetAssignment> psaToInsert = new List<PermissionSetAssignment>();
Id uidA = usersByName.get(uNameA).Id;
Id uidB = usersByName.get(uNameB).Id;
Id uidC = usersByName.get(uNameC).Id;

if (!existingAssignments.contains(uidA + ':' + psMap.get('Hostel_Senior_Admin_PS'))) {
    psaToInsert.add(new PermissionSetAssignment(AssigneeId = uidA, PermissionSetId = psMap.get('Hostel_Senior_Admin_PS')));
}
if (!existingAssignments.contains(uidB + ':' + wardenPsg.Id)) {
    psaToInsert.add(new PermissionSetAssignment(AssigneeId = uidB, PermissionSetGroupId = wardenPsg.Id));
}
if (!existingAssignments.contains(uidC + ':' + psMap.get('Hostel_Staff_Intake_PS'))) {
    psaToInsert.add(new PermissionSetAssignment(AssigneeId = uidC, PermissionSetId = psMap.get('Hostel_Staff_Intake_PS')));
}
if (!psaToInsert.isEmpty()) {
    insert psaToInsert;
}

Map<String, Id> grpMap = new Map<String, Id>();
for (Group g : [SELECT Id, DeveloperName FROM Group WHERE DeveloperName IN ('Hostel_Wardens_Group', 'Warden_Review_Queue', 'Senior_Admin_Exception_Queue')]) {
    grpMap.put(g.DeveloperName, g.Id);
}

Set<String> existingGm = new Set<String>();
for (GroupMember gm : [SELECT GroupId, UserOrGroupId FROM GroupMember WHERE GroupId IN :grpMap.values()]) {
    existingGm.add(gm.GroupId + ':' + gm.UserOrGroupId);
}

List<GroupMember> gmToInsert = new List<GroupMember>();
if (!existingGm.contains(grpMap.get('Hostel_Wardens_Group') + ':' + uidB)) {
    gmToInsert.add(new GroupMember(GroupId = grpMap.get('Hostel_Wardens_Group'), UserOrGroupId = uidB));
}
if (!existingGm.contains(grpMap.get('Warden_Review_Queue') + ':' + uidB)) {
    gmToInsert.add(new GroupMember(GroupId = grpMap.get('Warden_Review_Queue'), UserOrGroupId = uidB));
}
if (!existingGm.contains(grpMap.get('Senior_Admin_Exception_Queue') + ':' + uidA)) {
    gmToInsert.add(new GroupMember(GroupId = grpMap.get('Senior_Admin_Exception_Queue'), UserOrGroupId = uidA));
}
if (!gmToInsert.isEmpty()) {
    insert gmToInsert;
}

System.debug('Setup Complete! User A=' + uidA + ' | User B=' + uidB + ' | User C=' + uidC);
