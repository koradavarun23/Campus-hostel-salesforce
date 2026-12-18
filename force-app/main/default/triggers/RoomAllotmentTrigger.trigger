/**
 * @description Single trigger on Room_Allotment__c delegating all logic to RoomAllotmentTriggerHandler.
 */
trigger RoomAllotmentTrigger on Room_Allotment__c (
    before insert,
    before update,
    after insert,
    after update,
    after delete,
    after undelete
) {
    if (Trigger.isBefore) {
        RoomAllotmentTriggerHandler.handleBeforeSave(Trigger.new, Trigger.oldMap);
    } else if (Trigger.isAfter) {
        RoomAllotmentTriggerHandler.handleAfterChange(Trigger.new, Trigger.oldMap);
    }
}
