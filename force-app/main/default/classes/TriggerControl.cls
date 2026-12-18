/**
 * @description Provides per-record trigger recursion guards and checks Automation_Switch__c on/off toggle.
 */
public with sharing class TriggerControl {
    @TestVisible
    private static Set<String> processedRecordEvents = new Set<String>();

    /**
     * @description Returns true if triggers are disabled via Automation_Switch__c custom setting.
     */
    public static Boolean isDisabled() {
        return HostelConfigService.areTriggersDisabled();
    }

    /**
     * @description Filters records not yet processed for the given trigger operation in this transaction.
     */
    public static List<SObject> filterUnprocessed(System.TriggerOperation op, List<SObject> records) {
        List<SObject> result = new List<SObject>();
        if (records == null) {
            return result;
        }
        String opPrefix = String.valueOf(op) + ':';
        for (SObject rec : records) {
            String key = opPrefix + String.valueOf(rec.Id);
            if (!processedRecordEvents.contains(key)) {
                processedRecordEvents.add(key);
                result.add(rec);
            }
        }
        return result;
    }

    /**
     * @description Clears recursion tracking state (for test scenarios testing re-entry).
     */
    @TestVisible
    public static void reset() {
        processedRecordEvents.clear();
    }
}
