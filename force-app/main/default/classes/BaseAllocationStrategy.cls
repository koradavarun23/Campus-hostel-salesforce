/**
 * @description Abstract base class providing shared operational, gender, and capacity checks for allocation strategies.
 */
public abstract class BaseAllocationStrategy implements IRoomAllocationStrategy {
    public abstract Room__c selectBestRoom(Hostel_Request__c request, Hostel_Student__c student, List<Room__c> candidateRooms);
    public abstract String getStrategyName();

    /**
     * @description Validates whether a student's gender is compatible with the hostel's type.
     */
    public static Boolean isGenderCompatible(String hostelType, String studentGender) {
        if (String.isBlank(hostelType) || hostelType == 'Co-Ed') {
            return true;
        }
        if (hostelType == 'Boys') {
            return studentGender == 'Male';
        }
        if (hostelType == 'Girls') {
            return studentGender == 'Female';
        }
        return false;
    }

    /**
     * @description Checks whether a room is operational and has remaining beds (or permits exception override).
     */
    protected Boolean isRoomEligible(Room__c room, Hostel_Student__c student, Boolean allowOverbooking) {
        if (room == null || room.Maintenance_Status__c != 'Operational') {
            return false;
        }
        String hostelType = room.Hostel__r != null ? room.Hostel__r.Hostel_Type__c : null;
        if (!allowOverbooking && student != null && !isGenderCompatible(hostelType, student.Gender__c)) {
            return false;
        }
        Decimal available = room.Available_Beds__c != null ? room.Available_Beds__c : 0;
        return available > 0 || allowOverbooking;
    }

    /**
     * @description Scores a room candidate by tier match and remaining availability.
     */
    protected Integer scoreCandidate(Room__c room, String preferredTier, String priorityTier) {
        Integer score = 0;
        if (String.isNotBlank(priorityTier) && room.Room_Tier__c == priorityTier) {
            score += 200;
        } else if (String.isNotBlank(preferredTier) && room.Room_Tier__c == preferredTier) {
            score += 100;
        }
        Decimal avail = room.Available_Beds__c != null ? room.Available_Beds__c : 0;
        if (avail > 0) {
            score += 50 + Integer.valueOf(avail);
        }
        return score;
    }
}
