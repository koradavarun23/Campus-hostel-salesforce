/**
 * @description Batchable and Schedulable job expiring stale hostel requests beyond the configured retention window.
 */
public with sharing class WaitlistExpiryBatch implements Database.Batchable<SObject>, Schedulable, Database.Stateful {
    @TestVisible
    public Integer processedCount = 0;

    public Database.QueryLocator start(Database.BatchableContext bc) {
        Hostel_Rule_Config__mdt cfg = HostelConfigService.getRuleConfig();
        Integer expiryDays = cfg.Request_Expiry_Days__c != null ? Integer.valueOf(cfg.Request_Expiry_Days__c) : 30;
        Date cutoffDate = Date.today().addDays(-expiryDays);

        return Database.getQueryLocator([
            SELECT Id, Status__c, Application_Date__c
            FROM Hostel_Request__c
            WHERE Status__c IN ('Submitted', 'Under Review')
            AND Application_Date__c <= :cutoffDate
        ]);
    }

    public void execute(Database.BatchableContext bc, List<Hostel_Request__c> scope) {
        for (Hostel_Request__c req : scope) {
            req.Status__c = 'Expired';
            processedCount++;
        }
        if (!scope.isEmpty()) {
            update scope;
        }
    }

    public void finish(Database.BatchableContext bc) {
        System.debug(LoggingLevel.INFO, 'WaitlistExpiryBatch finished. Total expired requests: ' + processedCount);
    }

    public void execute(SchedulableContext sc) {
        Hostel_Rule_Config__mdt cfg = HostelConfigService.getRuleConfig();
        Integer chunkSize = cfg.Batch_Chunk_Size__c != null ? Integer.valueOf(cfg.Batch_Chunk_Size__c) : 200;
        Database.executeBatch(new WaitlistExpiryBatch(), chunkSize);
    }
}
