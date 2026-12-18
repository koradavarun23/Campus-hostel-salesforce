/**
 * @description Factory returning the appropriate IRoomAllocationStrategy implementation based on request type.
 */
public with sharing class AllocationStrategyFactory {
    public static IRoomAllocationStrategy getStrategy(Hostel_Request__c request) {
        if (request != null && request.Is_Exception_Request__c == true) {
            return new ExceptionAllocationStrategy();
        }
        return new SeniorityAllocationStrategy();
    }
}
