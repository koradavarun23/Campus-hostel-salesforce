/**
 * @description Standard seniority-driven allocation strategy honoring strict bed availability and minimum seniority threshold.
 */
public with sharing class SeniorityAllocationStrategy extends BaseAllocationStrategy {
    public override String getStrategyName() {
        return 'SeniorityAllocationStrategy';
    }

    public override Room__c selectBestRoom(Hostel_Request__c request, Hostel_Student__c student, List<Room__c> candidateRooms) {
        if (request == null || candidateRooms == null || candidateRooms.isEmpty()) {
            return null;
        }

        Hostel_Rule_Config__mdt cfg = HostelConfigService.getRuleConfig();
        Decimal minScore = cfg.Min_Seniority_Score__c != null ? cfg.Min_Seniority_Score__c : 0;
        Decimal reqScore = request.Seniority_Score__c != null ? request.Seniority_Score__c : 0;

        Room__c bestRoom = null;
        Integer bestScore = -1;

        for (Room__c room : candidateRooms) {
            if (!isRoomEligible(room, student, false)) {
                continue;
            }
            // High-seniority applicants (>= threshold) get exact tier preference priority; juniors get any standard bed.
            String preferredTier = reqScore >= minScore ? request.Preferred_Room_Tier__c : 'Standard';
            Integer candidateScore = scoreCandidate(room, preferredTier, null);
            if (candidateScore > bestScore) {
                bestScore = candidateScore;
                bestRoom = room;
            }
        }
        return bestRoom;
    }
}
