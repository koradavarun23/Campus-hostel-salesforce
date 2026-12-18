/**
 * @description Provides cached access to Hostel_Rule_Config__mdt Custom Metadata and Automation_Switch__c Hierarchy Custom Setting.
 */
public with sharing class HostelConfigService {
    @TestVisible
    private static Hostel_Rule_Config__mdt mockConfig;
    @TestVisible
    private static Boolean forceFallback = false;

    /**
     * @description Returns the active Default_Campus_Rules custom metadata record (or @TestVisible override).
     */
    public static Hostel_Rule_Config__mdt getRuleConfig() {
        if (mockConfig != null) {
            return mockConfig;
        }
        Hostel_Rule_Config__mdt cfg = forceFallback ? null : Hostel_Rule_Config__mdt.getInstance('Default_Campus_Rules');
        if (cfg != null) {
            return cfg;
        }
        return new Hostel_Rule_Config__mdt(
            DeveloperName = 'Fallback_Defaults',
            Max_Room_Capacity__c = 4,
            Min_Seniority_Score__c = 30,
            Request_Expiry_Days__c = 30,
            Batch_Chunk_Size__c = 200,
            Allow_Exception_Override__c = true
        );
    }

    /**
     * @description Returns true when triggers are disabled for the current user via Hierarchy Custom Setting.
     */
    public static Boolean areTriggersDisabled() {
        Automation_Switch__c sw = Automation_Switch__c.getInstance();
        return sw != null && sw.Disable_Triggers__c == true;
    }

    /**
     * @description Returns true when async notifications are disabled via Hierarchy Custom Setting.
     */
    public static Boolean areNotificationsDisabled() {
        Automation_Switch__c sw = Automation_Switch__c.getInstance();
        return sw != null && sw.Disable_Notifications__c == true;
    }
}
