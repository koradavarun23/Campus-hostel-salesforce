/**
 * @description Exception allocation strategy for Senior Administrator approved overrides (prioritizes Accessible rooms for Medical/Accessibility cases).
 */
public with sharing class ExceptionAllocationStrategy extends BaseAllocationStrategy {
    public override String getStrategyName() {
        return 'ExceptionAllocationStrategy';
    }

    public override Room__c selectBestRoom(Hostel_Request__c request, Hostel_Student__c student, List<Room__c> candidateRooms) {
        if (request == null || candidateRooms == null || candidateRooms.isEmpty()) {
            return null;
        }
        if (String.isBlank(request.Exception_Justification__c)) {
            return null;
        }

        Hostel_Rule_Config__mdt cfg = HostelConfigService.getRuleConfig();
        Boolean allowOverride = cfg.Allow_Exception_Override__c == true;
        String priorityTier = (request.Exception_Category__c == 'Medical' || request.Exception_Category__c == 'Accessibility')
            ? 'Accessible'
            : request.Preferred_Room_Tier__c;

        // Pass 1: prefer rooms that still have open beds
        Room__c bestAvailable = pickBest(candidateRooms, student, request.Preferred_Room_Tier__c, priorityTier, false);
        if (bestAvailable != null) {
            return bestAvailable;
        }

        // Pass 2: if permitted by Custom Metadata, allow documented senior-admin override
        if (allowOverride) {
            return pickBest(candidateRooms, student, request.Preferred_Room_Tier__c, priorityTier, true);
        }
        return null;
    }

    private Room__c pickBest(List<Room__c> candidateRooms, Hostel_Student__c student, String preferredTier, String priorityTier, Boolean allowOverride) {
        Room__c bestRoom = null;
        Integer bestScore = -1;
        for (Room__c room : candidateRooms) {
            if (!isRoomEligible(room, student, allowOverride)) {
                continue;
            }
            Integer candidateScore = scoreCandidate(room, preferredTier, priorityTier);
            if (candidateScore > bestScore) {
                bestScore = candidateScore;
                bestRoom = room;
            }
        }
        return bestRoom;
    }
}
