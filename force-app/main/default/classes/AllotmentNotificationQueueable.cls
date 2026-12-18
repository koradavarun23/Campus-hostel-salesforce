/**
 * @description Queueable Apex job creating follow-up check-in tasks asynchronously after room allotment.
 */
public with sharing class AllotmentNotificationQueueable implements Queueable {
    private final List<Id> requestIds;

    public AllotmentNotificationQueueable(List<Id> requestIds) {
        this.requestIds = requestIds != null ? requestIds : new List<Id>();
    }

    public void execute(QueueableContext context) {
        if (requestIds.isEmpty() || HostelConfigService.areNotificationsDisabled()) {
            return;
        }

        List<Hostel_Request__c> requests = [
            SELECT Id, Name, OwnerId, Student__r.Name, Allotted_Room__r.Name
            FROM Hostel_Request__c
            WHERE Id IN :requestIds
        ];

        List<Task> tasksToCreate = new List<Task>();
        for (Hostel_Request__c req : requests) {
            // Queue owners cannot own standard Tasks; assign to current running user as fallback.
            Id assigneeId = String.valueOf(req.OwnerId).startsWith('005') ? req.OwnerId : UserInfo.getUserId();
            String roomName = req.Allotted_Room__r != null ? req.Allotted_Room__r.Name : 'Assigned Room';
            String studentName = req.Student__r != null ? req.Student__r.Name : 'Student';
            tasksToCreate.add(new Task(
                OwnerId = assigneeId,
                WhatId = req.Id,
                Subject = 'Send Allotment Letter - ' + studentName + ' (' + roomName + ')',
                Priority = 'Normal',
                Status = 'Not Started',
                ActivityDate = Date.today().addDays(1)
            ));
        }

        if (!tasksToCreate.isEmpty()) {
            insert tasksToCreate;
        }
    }
}
