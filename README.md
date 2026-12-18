# Campus Hostel Allotment Requests — Brightpath EdTech Solutions

A full-stack **Salesforce Lightning CRM** application built for **Brightpath EdTech Solutions** to manage campus hostel room requests, seniority-ranked bed allocations, documented Senior Administrator exceptions, multi-tier security, declarative & Apex automation, LWC interactive room matching, and executive analytics.

---

## Key Architecture & Features

- **5-Object Relational Model (Platform-License Ready):** `Hostel__c`, `Room__c` (Master-Detail), `Hostel_Student__c`, `Hostel_Request__c` (AutoNumber `REQ-{0000}`, Standard & Seniority Exception Record Types), and `Room_Allotment__c` (Junction Object AutoNumber `ALLOT-{0000}`), with Lookup Filters, External IDs (`Hostel_Code__c`, `Room_Code__c`, `Roll_Number__c`), Roll-Up Summaries, and zero-division-guarded Formulas.
- **Multi-Tier Security Model:** Role Hierarchy (`Chief Warden → Hostel Warden → Hostel Staff`), Private OWD on `Hostel_Student__c` & `Hostel_Request__c`, Criteria-Based Sharing (`Share_Submitted_Requests_With_Wardens`), Permission Sets & `Warden_PSG` Permission Set Group, Field-Level Security hiding `Guardian_Phone__c` & `Exception_Justification__c` from Front-Desk Staff, and Field History Tracking.
- **Declarative Automation (4 Flows, 4 Validation Rules, 2-Tier Approval):**
  - Validation Rules supporting `$Permission.Bypass_Hostel_Rules`.
  - Before-Save Flow (`Hostel_Request_Before_Save_Routing`), After-Save Flow with Fault Path (`Hostel_Request_After_Save_Allotment`), 48h SLA Scheduled Path (`Hostel_Request_SLA_Escalation_Path`), Daily Scheduled Expiry Flow (`Expire_Stale_Hostel_Requests_Daily`), and Guided Screen Flow (`Quick_Hostel_Request_Wizard`).
  - 2-Tier Approval Process (`Hostel_Request_Approval`) routing standard requests to `Warden_Review_Queue` and exceptions to `Senior_Admin_Exception_Queue`.
- **OOP Apex, Async & REST API:**
  - Strategy Pattern (`IRoomAllocationStrategy` → `BaseAllocationStrategy` → `SeniorityAllocationStrategy`, `ExceptionAllocationStrategy`, `AllocationStrategyFactory`).
  - Zero hardcoding via Custom Metadata (`Hostel_Rule_Config__mdt`) and Hierarchy Custom Setting (`Automation_Switch__c`).
  - Bulkified Trigger + Handler (`RoomAllotmentTrigger` + `RoomAllotmentTriggerHandler` + `TriggerControl` recursion guard).
  - `AllotmentNotificationQueueable`, `WaitlistExpiryBatch` (`Batchable` + `Schedulable`), `Hostel_Allotment_Event__e` Platform Event, and `HostelAvailabilityRest` (`@RestResource` `/services/apexrest/v1/hostel/availability/*`).
- **Lightning Web Component (`availableRoomsFinder`):** Real-time operational room filtering, OOP strategy recommendation badge, loading/empty/error states, one-click room allotment with `ShowToastEvent`, `refreshApex`, and `notifyRecordUpdateAvailable`.
- **Analytics:** 4 Custom Report Types, Summary (Bucket + Formula), Matrix (Occupancy Formula), Cross-Filter, Joined Report, and a `LoggedInUser` Dynamic Dashboard (`Hostel Operations Command Center`) with color thresholds.

---

## Verified Apex Test & Bulk Coverage

- **Test Suite:** `AllocationStrategyTest`, `RoomAllotmentTriggerTest`, `HostelAsyncAndRestTest`, `HostelRoomControllerTest`
- **Pass Rate:** `12/12` (`100%`) including `200`-record bulk trigger tests and `System.runAs` restricted-user FLS tests.
- **Overall & Per-Class Code Coverage (Clean 2nd Org Run `707fj00001VOTkv`):** **`96%` Org-Wide Coverage** and **`90% – 100%`** across every Apex class and trigger (`>= 75%` per class and `>= 85%` overall project threshold met).
- **Declarative 200-Record Bulk Test:** `200/200` `Hostel_Request__c` records routed cleanly (`SOQL: 5/100`, `DML: 3/150`).

---

## Quick Deployment Guide (New / Second Org)

```powershell
# 1. Authenticate target Developer Edition org
sf org login web --alias hostel-org2 --set-default

# 2. Run automated two-pass deployment (handles Lookup Filter field ordering + assigns permset)
.\scripts\deploy-to-org.ps1 -TargetOrg hostel-org2

# 3. Create the 3 persona test users and seed sample data
sf apex run --file scripts\apex\setup_test_users.apex --target-org hostel-org2

# 4. Run full project Apex test suite with code coverage
sf apex run test --tests AllocationStrategyTest --tests RoomAllotmentTriggerTest --tests HostelAsyncAndRestTest --tests HostelRoomControllerTest --code-coverage --result-format human --target-org hostel-org2 --wait 10
```

---

## Documentation Artifacts

- [Solution Design Document](docs/SOLUTION_DESIGN_DOCUMENT.md)
- [Final Project Submission Report](docs/PROJECT_SUBMISSION_REPORT.md)
- [Demo Video & UAT Voiceover Script](docs/DEMO_VIDEO_SCRIPT.md)
