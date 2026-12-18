/**
 * @description Strategy interface defining room selection behavior for campus hostel requests.
 */
public interface IRoomAllocationStrategy {
    /**
     * @description Selects the optimal Room__c from candidateRooms for a request and student, or null if none qualify.
     */
    Room__c selectBestRoom(Hostel_Request__c request, Hostel_Student__c student, List<Room__c> candidateRooms);

    /**
     * @description Returns the descriptive strategy identifier for audit logging and UI display.
     */
    String getStrategyName();
}
