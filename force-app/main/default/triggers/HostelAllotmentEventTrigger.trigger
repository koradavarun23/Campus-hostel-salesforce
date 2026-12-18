/**
 * @description Platform Event subscriber logging confirmed hostel allotments.
 */
trigger HostelAllotmentEventTrigger on Hostel_Allotment_Event__e (after insert) {
    for (Hostel_Allotment_Event__e evt : Trigger.new) {
        System.debug(
            LoggingLevel.INFO,
            'HostelAllotmentEvent processed => AllotmentId=' + evt.Allotment_Id__c +
            ', Hostel=' + evt.Hostel_Name__c +
            ', Room=' + evt.Room_Number__c +
            ', Exception=' + evt.Is_Exception__c
        );
    }
}
