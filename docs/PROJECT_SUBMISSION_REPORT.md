# Campus Hostel Allotment Requests: Salesforce CRM Project Documentation

> **Note:** Replace `[bracketed placeholders]` below with your personal details, links, and captured screenshots before exporting to PDF/Word for final submission.

| Item | Details |
| :--- | :--- |
| **Project** | Campus Hostel Allotment Requests (Client: Brightpath EdTech Solutions) |
| **Learner name and ID** | `[Your Full Name, Learner ID]` |
| **Batch and trainer** | `[Batch Name, Trainer Name]` |
| **Submission date** | `[DD Month YYYY]` |
| **Developer Edition org** | `https://orgfarm-875e7217d3-dev-ed.develop.my.salesforce.com` |
| **Git repository** | https://github.com/koradavarun23/Campus-hostel-salesforce |
| **Demo video (unlisted)** | `[Your Unlisted YouTube / Google Drive Link]` |

**Declaration:** This work is my own and all sources are listed in the Appendix. `[Your Full Name, Date]`

---

## 1. Project Overview

**Brightpath EdTech Solutions** operates multiple residential campus hostels (`Boys`, `Girls`, and `Co-Ed` blocks) serving undergraduate and postgraduate learners. Previously, hostel applications and bed assignments were tracked in disconnected spreadsheets, causing delayed reviews, accidental double-allotments, and untracked seniority overrides. This Salesforce Lightning CRM application (**Campus Hostel CRM**) enables front-desk staff to capture student accommodation intakes, wardens to review and allot rooms ranked by seniority and live bed availability, and senior administrators to govern documented exception approvals with full auditability.

**Key features:**
1. **Seniority-Ranked Room Allocation & Live Capacity Roll-Ups** across `Hostel__c`, `Room__c`, `Hostel_Student__c`, `Hostel_Request__c`, and `Room_Allotment__c`.
2. **Documented Two-Tier Exception Approval Workflow** routing standard requests to Wardens and seniority/medical exceptions to Senior Administrators (`Chief Warden`).
3. **Interactive LWC Room Finder (`availableRoomsFinder`)** powered by an OOP Strategy Engine (`SeniorityAllocationStrategy` / `ExceptionAllocationStrategy`) with one-click allotment, toast feedback, and live refresh.
4. **Multi-Tier Security & Dynamic Analytics** enforcing role-based and FLS data boundaries alongside real-time Summary, Matrix, Cross-Filter, Joined Reports, and a Dynamic Dashboard.

---

## 2. Objectives

The primary goal of Campus Hostel CRM is to standardize Brightpath EdTech Solutions' residential allotment lifecycle inside a secure, scalable, and automated multi-tenant Salesforce platform.

- **Fair & Transparent Prioritization:** Business value — automates `Seniority_Score__c` calculation (`Academic Year` + `Distance From Campus`) so high-priority students receive optimal room tiers first.
- **Zero-Overbooking & Data Integrity:** Business value — combines Lookup Filters, Validation Rules, Roll-Up Summaries, Duplicate Rules, and a bulkified Apex Trigger to eliminate double allotments and capacity breaches.
- **Auditability & Role-Scoped Governance:** Business value — tracks field history, locks records during approval, restricts confidential guardian data via FLS, and delivers viewer-scoped executive dashboards.

---

## 3. Requirement Analysis and Scope

**Business requirements:** Brightpath EdTech Solutions needs a unified portal where front-desk staff capture student profiles and accommodation requests, wardens verify operational bed availability and assign rooms based on seniority, and senior administrators review and approve documented medical, merit, or hardship exceptions. The system must prevent duplicate student records, stop over-capacity or gender-incompatible room assignments, escalate unreviewed requests after 48 hours, expire stale applications after 30 days, and provide management occupancy analytics.

**Scope:**
- **In scope:** Custom 5-object relational schema (`Hostel__c`, `Room__c`, `Hostel_Student__c`, `Hostel_Request__c`, `Room_Allotment__c`), data upsert via External IDs, multi-tier OWD/Role/PSG/FLS security, Validation Rules with bypass permission, 4 Flows (Before-Save, After-Save + Fault Path, 48h Scheduled Path, Daily Scheduled, Screen Flow), 2-Tier Approval Process, OOP Apex Strategies, Bulkified Trigger/Handler, Batch/Queueable/Platform Event/REST API, LWC Room Finder, 4 Reports + Dynamic Dashboard.
- **Out of scope:** Hostel fee billing/payment gateway integration, biometric mess attendance sync, external student self-service Experience Cloud portal (planned for Future Scope).

**Personas and licence plan:**
- **System Administrator (`Varun Korada`):** `Salesforce` license, `System Administrator` profile — full build, bypass custom permission (`Bypass_Hostel_Rules`), deployment.
- **Test User A (`Chief Warden / Senior Administrator`):** `Salesforce` license, `Standard User` profile, Role `Chief_Warden`, Permission Set `Hostel_Senior_Admin_PS`.
- **Test User B (`Hostel Warden`):** `Salesforce Platform` license, `Standard Platform User` profile, Role `Hostel_Warden`, Permission Set Group `Warden_PSG` (`Hostel_Warden_Ops_PS` + `Hostel_Warden_Analytics_PS`).
- **Test User C (`Hostel Front-Desk Staff`):** `Salesforce Platform` license, `Standard Platform User` profile, Role `Hostel_Staff`, Permission Set `Hostel_Staff_Intake_PS`.

**Data model and security model:** Five custom objects model buildings, rooms, students, requests, and bed allotments using Master-Detail chains for capacity roll-ups and Lookups on `Hostel_Request__c` to retain independent ownership/queues. Security enforces Private OWDs on `Hostel_Student__c` and `Hostel_Request__c`, a 3-tier Role Hierarchy, criteria-based sharing for Wardens, Permission Set Groups, and FLS hiding `Guardian_Phone__c` and `Exception_Justification__c` from Front-Desk Staff.

- **Figure 3-1:** `[Paste Screenshot: Schema Builder ERD showing all 5 custom objects and relationships]`
- **Figure 3-2:** `[Paste Screenshot: Setup → Company Information showing User Licenses (Salesforce & Salesforce Platform)]`

---

## 4. Implementation by Epic

### Epic A: Data Modelling and Relational Database Design (10 marks)

**Guidelines summary:** Custom objects avoid `Salesforce Platform` license restrictions on standard Sales/Service objects while supporting full Roll-Up Summaries, Lookup Filters, and Private OWD sharing.

**User stories covered:** `US-01` to `US-06` (Manage Hostels & Rooms, Register Students, Submit Requests, Track Allotments, Compute Seniority & Availability).

- **A.1 Objects and tabs:**
  - `Hostel__c` (`Hostel` / Text Name): Campus residential block (`Hostel` tab, `Custom24: Building`).
  - `Room__c` (`Room` / Text Room Number): Individual rooms within a hostel (`Rooms` tab, `Custom55: Books`).
  - `Hostel_Student__c` (`Hostel Student` / Text Student Name): Applicant student profiles (`Hostel Students` tab, `Custom15: People`). *Named `Hostel_Student__c` to remain isolated from an unrelated pre-existing `Student__c` object in the org.*
  - `Hostel_Request__c` (`Hostel Request` / AutoNumber `REQ-{0000}`): Application lifecycle (`Hostel Requests` tab, `Custom18: Form`).
  - `Room_Allotment__c` (`Room Allotment` / AutoNumber `ALLOT-{0000}`): Junction object recording bed assignments (`Room Allotments` tab, `Custom48: Trophy`).
  - `[Paste Figure A-1a: Object Manager custom objects | Figure A-1b: Campus Hostel CRM navigation tabs]`

- **A.2 Fields and data types:**
  - **Auto-Numbers:** `Hostel_Request__c.Name` (`REQ-{0000}`), `Room_Allotment__c.Name` (`ALLOT-{0000}`).
  - **External IDs (Unique):** `Hostel__c.Hostel_Code__c` (`Text(20)`), `Room__c.Room_Code__c` (`Text(30)`), `Hostel_Student__c.Roll_Number__c` (`Text(30)`).
  - **Key Picklists & Help Text:** `Hostel_Type__c` (`Boys`, `Girls`, `Co-Ed`), `Academic_Year__c` (`1st Year`–`Postgraduate`), `Status__c` (`Draft` → `Allotted`/`Expired`), `Exception_Category__c` (`Medical`, `Accessibility`, `Special Merit`, `Hardship / Financial`, `Administrative Override`). Every operational field includes inline Help Text explaining business rules.
  - `[Paste Figure A-2: Hostel_Request__c / Hostel_Student__c Fields & Relationships setup]`

- **A.3 Relationships:**
  - `Hostel__c → Room__c` (**Master-Detail**): Rooms cannot exist without a parent Hostel; enables Hostel capacity roll-ups.
  - `Hostel_Student__c + Room__c → Room_Allotment__c` (**Junction Object via 2 Master-Detail fields**): Models many-to-many historical and active student-bed assignments and enables roll-ups on both parents.
  - `Hostel_Student__c → Hostel_Request__c` & `Hostel__c → Hostel_Request__c` (**Lookups**): Preserves independent `OwnerId` on `Hostel_Request__c` so Queues, Private OWD, and Sharing Rules work.
  - `Hostel_Request__c.Allotted_Room__c` (**Filtered Lookup**): Enforces `Room__c.Hostel__c = $Source.Preferred_Hostel__c` AND `Room__c.Maintenance_Status__c = 'Operational'`.
  - `[Paste Figure A-3: Allotted_Room__c Lookup Filter setup & filtered lookup search result]`

- **A.4 Formula and roll-up summary fields:**
  - **Roll-Up Summaries:** `Room__c.Occupied_Beds__c` (`COUNT` of Active `Room_Allotment__c`), `Hostel_Student__c.Active_Allotments__c` (`COUNT` of Active `Room_Allotment__c`), `Hostel__c.Total_Rooms__c` (`COUNT` of `Room__c`), `Hostel__c.Total_Capacity__c` (`SUM` of `Room__c.Capacity__c`).
  - **Formulas & Edge Cases:**
    - `Room__c.Available_Beds__c`: `MAX(0, Capacity__c - Occupied_Beds__c)` — prevents negative available beds during exception overbooking.
    - `Room__c.Occupancy_Percent__c`: `IF(Capacity__c <= 0, 0, Occupied_Beds__c / Capacity__c)` — guards against divide-by-zero when capacity is 0.
    - `Hostel_Request__c.Seniority_Score__c`: `CASE(TEXT(Student__r.Academic_Year__c), "Postgraduate", 50, "4th Year", 40, "3rd Year", 30, "2nd Year", 20, "1st Year", 10, 0) + MIN(50, BLANKVALUE(Student__r.Distance_From_Campus_km__c, 0) / 10)` — `BLANKVALUE` safely handles missing home distance.
  - `[Paste Figure A-4a: Formula definition | Figure A-4b: Calculated Seniority Score & Available Beds on live records]`

- **A.5 Data model diagram:**
  - `[Paste Figure A-5a: Schema Builder export | Figure A-5b: Solution ERD diagram from Section 1 of SDD]`

---

### Epic B: Solution Configuration and Data Management (6 marks)

**User stories covered:** `US-07` to `US-12` (App Navigation, Request Record Types, Path & Dynamic Forms, Queues, Bulk CSV Upsert, Duplicate Prevention).

- **B.1 Lightning app (`Campus_Hostel_CRM`):** Built in App Manager (`Campus Hostel CRM`) with tabs (`Home`, `Hostel Requests`, `Hostel Students`, `Hostels`, `Rooms`, `Room Allotments`, `Tasks`, `Reports`, `Dashboards`), Utility Bar (`Campus_Hostel_CRM_UtilityBar`: `Quick_Hostel_Request_Wizard` Flow, `Recent Items`, `Notes`), assigned to Admin and Hostel Permission Sets.
  - `[Paste Figure B-1: App Manager Campus Hostel CRM + Utility Bar runtime]`
- **B.2 Record types and page layouts:** Two Record Types on `Hostel_Request__c`: `Standard_Request` (`Standard Request Layout`) and `Seniority_Exception` (`Seniority Exception Layout` adding the `Seniority Exception Details` section).
  - `[Paste Figure B-2: Record Types & Page Layout Assignment screenshot]`
- **B.3 Lightning pages, Dynamic Forms and Path:** `Hostel_Request_Record_Page` FlexiPage embeds `availableRoomsFinder` LWC, `PathAssistant` (`Hostel_request` on `Status__c` guiding users through `Draft → Submitted → Under Review → Approved → Allotted`), and Dynamic Forms visibility on exception details (`Is_Exception_Request__c = true`).
  - `[Paste Figure B-3: Lightning Record Page with Path & Dynamic Forms]`
- **B.4 Business-process setup:** Created `Warden_Review_Queue` (`Test User B`) and `Senior_Admin_Exception_Queue` (`Test User A`) on `Hostel_Request__c`. *Design note:* Standard Salesforce Lead/Case Assignment Rules, Escalation Rules, Web-to-Lead/Case, Quotes, and Forecasts apply only to Sales/Service standard objects (unavailable under `Salesforce Platform` licenses), so queue assignment and 48h SLA escalation are implemented natively via Flows on `Hostel_Request__c`.
  - `[Paste Figure B-4: Setup → Queues (Warden Review Queue & Senior Admin Exception Queue)]`
- **B.5 Data loading:** Loaded `data/hostels.csv` (`4` rows, upsert key `Hostel_Code__c`), `data/rooms.csv` (`10` rows, upsert key `Room_Code__c` + parent `Hostel_Code__c`), and `data/students.csv` (`12` rows, upsert key `Roll_Number__c`) via **Data Import Wizard** (`0` failures). Executed a **2nd upsert run** with `data/students_upsert_round2.csv` (`5` rows: `3` existing updated, `2` new inserted = `14` total students, **0 duplicates**).
  - `[Paste Figure B-5a: Run 1 Import Summary | Figure B-5b: Run 2 Upsert Bulk Data Load Job showing 0 duplicates]`
- **B.6 Duplicate rules, matching rules, and Storage Usage:** Created active `Student_Name_Year_Match` Matching Rule (`Name` Exact + `Academic_Year__c` Exact) and `Hostel_Student_Duplicate_Check` Duplicate Rule (`Block`). Verified manual duplicate entry is blocked and captured org Storage Usage.
  - `[Paste Figure B-6a: Duplicate Rule block alert | Figure B-6b: Setup → Storage Usage page]`

---

### Epic C: Multi-tier Security Model (8 marks)

**User stories covered:** `US-13` to `US-18` (User Provisioning, Access Matrix, FLS, Role Hierarchy, Sharing Rules & Manual Sharing, Field History, Restricted User Proofs).

- **C.1 User management:** Provisioned `Test User A` (`Standard User` / `Salesforce`, Role `Chief_Warden`), `Test User B` (`Standard Platform User` / `Salesforce Platform`, Role `Hostel_Warden`), and `Test User C` (`Standard Platform User` / `Salesforce Platform`, Role `Hostel_Staff`) via `scripts/apex/setup_test_users.apex`.
  - `[Paste Figure C-1: Setup → Users list showing licenses, profiles, and roles]`
- **C.2 Profiles, permission sets and permission set groups:**
  - `Hostel_Senior_Admin_PS` → `Test User A`
  - `Warden_PSG` (**Permission Set Group** combining `Hostel_Warden_Ops_PS` + `Hostel_Warden_Analytics_PS`) → `Test User B`
  - `Hostel_Staff_Intake_PS` → `Test User C`
  - *(See Section 2 of [Solution Design Document](SOLUTION_DESIGN_DOCUMENT.md) for the complete Role/Object/FLS Access Matrix.)*
  - `[Paste Figure C-2: Setup → Permission Set Groups (Warden_PSG)]`
- **C.3 Field-level security:** `Hostel_Student__c.Guardian_Phone__c`, `Hostel_Request__c.Exception_Justification__c`, and `Hostel_Request__c.Exception_Approved_By__c` are omitted from `Hostel_Staff_Intake_PS` (hidden from `Test User C`); `Guardian_Phone__c` is Read-Only for Wardens (`Test User B`).
  - `[Paste Figure C-3: Hostel_Staff_Intake_PS Object Settings showing Guardian Phone hidden]`
- **C.4 Org-wide defaults and role hierarchy:** OWD set to `Private` on `Hostel_Student__c` and `Hostel_Request__c`; `Public Read Only` on `Hostel__c`; `ControlledByParent` on `Room__c` and `Room_Allotment__c`. Role Hierarchy `Chief_Warden → Hostel_Warden → Hostel_Staff` enables `Test User B` (`Login As`) to view `REQ-0001` created by subordinate `Test User C`.
  - `[Paste Figure C-4a: Sharing Settings OWD | Figure C-4b: Role Hierarchy | Figure C-4c: Login As Test User B viewing REQ-0001]`
- **C.5 Sharing rules and manual sharing:** Criteria-based Sharing Rule `Share_Submitted_Requests_With_Wardens` grants `Read/Write` on `Hostel_Request__c` (`Status__c = Submitted, Under Review`) to `Hostel_Wardens_Group`. Manual Sharing demonstrated on `Draft` requests/students via the record **Sharing** action.
  - `[Paste Figure C-5a: Criteria-Based Sharing Rule | Figure C-5b: Manual Sharing dialog & result]`
- **C.6 Field history tracking:** Enabled history tracking on `Hostel_Request__c` (`Status__c`, `Allotted_Room__c`, `Is_Exception_Request__c`, `Exception_Category__c`, `Exception_Justification__c`), `Room__c` (`Capacity__c`, `Maintenance_Status__c`), and `Room_Allotment__c` (`Status__c`, `Allotment_Date__c`).
  - `[Paste Figure C-6: Set History Tracking config + Hostel Request History related list]`
- **C.7 Security proof (`Login As Test User C`):**
  - Opening `Rohan Verma` as `Test User C` proves `Guardian_Phone__c` is completely invisible (`FLS hidden field`).
  - Navigating directly to `REQ-0002` (owned by `Test User B` in `Draft`) returns **Insufficient Privileges**.
  - `[Paste Figure C-7a: Hidden Guardian Phone as Test User C | Figure C-7b: Insufficient Privileges error on REQ-0002]`

---

### Epic D: Business Logic Automation, Declarative (12 marks)

**User stories covered:** `US-19` to `US-25` (Data Validation, Auto-Routing, Guided Intake, SLA Escalation, Stale Request Expiry, 2-Tier Exception Approval, Bulk Safety).

- **D.1 Validation rules:**
  - `Exception_Requires_Justification` (`Hostel_Request__c`): Blocks exception requests lacking `Exception_Category__c` or `< 20` characters in `Exception_Justification__c` unless `$Permission.Bypass_Hostel_Rules` is active.
  - `Room_Capacity_Bounds` (`Room__c`): Enforces `1–4` beds unless bypassed.
  - `Prevent_Duplicate_Active_Allotment` (`Room_Allotment__c`): Blocks a 2nd `Active` allotment when `Student__r.Active_Allotments__c >= 1` (unless `Exception_Override__c` or bypass permission).
  - `Checkout_After_Allotment` (`Room_Allotment__c`): Enforces `Expected_Checkout_Date__c > Allotment_Date__c`.
  - `[Paste Figure D-1a: Validation Rule config | Figure D-1b: Validation error triggered on UI]`
- **D.2 Record-triggered flows:**
  - `Hostel_Request_Before_Save_Routing` (**Before-Save** chosen to stamp `Application_Date__c` via `BLANKVALUE` and set `OwnerId` to `Warden_Review_Queue` or `Senior_Admin_Exception_Queue` with zero extra DML).
  - `Hostel_Request_After_Save_Allotment` (**After-Save** chosen because creating child `Room_Allotment__c` and `Task` records requires committed `Id`; includes an explicit **Fault Path** creating a high-priority `Hostel Allotment Flow Fault` task).
  - `[Paste Figure D-2a: Before-Save Flow canvas | Figure D-2b: After-Save Flow canvas showing Fault Path]`
- **D.3 Screen flow:** `Quick_Hostel_Request_Wizard` (hosted in Utility Bar) provides Student/Hostel/Tier selection, **Conditional Visibility** revealing Exception fields only when `Is_Exception_Checkbox = true`, screen input validation (`LEN >= 20`), and a **Friendly Error Screen** via Fault Connector.
  - `[Paste Figure D-3a: Screen Flow canvas | Figure D-3b: Utility Bar runtime with conditional fields]`
- **D.4 Scheduled flows and scheduled paths:**
  - `Hostel_Request_SLA_Escalation_Path`: **48-hour Scheduled Path** creating an `SLA Escalation` Task if status remains `Submitted` or `Under Review`.
  - `Expire_Stale_Hostel_Requests_Daily`: **Daily Scheduled Flow** (02:00 UTC) expiring `Submitted` requests older than 30 days.
  - `[Paste Figure D-4a: 48h Scheduled Path | Figure D-4b: Daily Scheduled Flow]`
- **D.5 Approval process (`Hostel_Request_Approval`):** Entry criteria `Status__c = Submitted`; initial lock (`AdminOnly`) + `Status__c = Under Review`; Step 1 routes standard requests to `Warden_Review_Queue`; Step 2 routes `Is_Exception_Request__c = true` to `Senior_Admin_Exception_Queue`; Final Approval unlocks & sets `Approved` (triggering After-Save Flow); Rejection sets `Rejected`.
  - `[Paste Figure D-5a: Approval Process steps & actions | Figure D-5b: Approved record + auto-created Allotment & Task]`
- **D.6 Bulk test (200 records):** Executed `scripts/apex/bulk_test_declarative.apex` inserting 200 `Hostel_Request__c` records and bulk-updating all 200 to `Submitted`. **Result:** `200/200` routed to `Warden_Review_Queue` in a single transaction (`SOQL: 5/100`, `DML: 3/150`, `DML rows: 600/10000`).
  - `[Paste Figure D-6: Developer Console Debug Only log proving 200/200 bulk update passed]`

---

### Epic E: Apex Programming and Platform Fundamentals (12 marks)

**User stories covered:** `US-26` to `US-32` (OOP Strategy Selection, Metadata Configuration, Capacity Trigger Guard, Analytics SOQL, Async Expiry/Notifications, External Availability API).

- **E.1 Object-oriented design:** Implemented Strategy Pattern (`IRoomAllocationStrategy` interface → `BaseAllocationStrategy` abstract class with shared gender/capacity checks → `SeniorityAllocationStrategy` and `ExceptionAllocationStrategy` subclasses + `AllocationStrategyFactory`).
  ```apex
  public abstract class BaseAllocationStrategy implements IRoomAllocationStrategy {
      public abstract Room__c selectBestRoom(Hostel_Request__c request, Hostel_Student__c student, List<Room__c> candidateRooms);
      public static Boolean isGenderCompatible(String hostelType, String studentGender) {
          if (String.isBlank(hostelType) || hostelType == 'Co-Ed') return true;
          if (hostelType == 'Boys') return studentGender == 'Male';
          return hostelType == 'Girls' && studentGender == 'Female';
      }
      protected Boolean isRoomEligible(Room__c room, Hostel_Student__c student, Boolean allowOverbooking) {
          if (room == null || room.Maintenance_Status__c != 'Operational') return false;
          String hostelType = room.Hostel__r != null ? room.Hostel__r.Hostel_Type__c : null;
          if (!allowOverbooking && student != null && !isGenderCompatible(hostelType, student.Gender__c)) return false;
          return (room.Available_Beds__c != null ? room.Available_Beds__c : 0) > 0 || allowOverbooking;
      }
  }
  ```
- **E.2 Custom metadata types and custom settings:** `Hostel_Rule_Config__mdt` (`Default_Campus_Rules`: `Max_Room_Capacity__c = 4`, `Min_Seniority_Score__c = 30`, `Request_Expiry_Days__c = 30`, `Batch_Chunk_Size__c = 200`, `Allow_Exception_Override__c = true`) and Hierarchy Custom Setting `Automation_Switch__c` (`Disable_Triggers__c`, `Disable_Notifications__c`), accessed via `HostelConfigService`.
  - `[Paste Figure E-2a: Custom Metadata record | Figure E-2b: Hierarchy Custom Setting]`
- **E.3 Trigger and handler (`RoomAllotmentTrigger` & `RoomAllotmentTriggerHandler`):** Uses `TriggerControl` per-record recursion guard (`filterUnprocessed`), `Automation_Switch__c` on/off switch, bulkified Maps/Sets tracking in-batch bed counts (`pendingBedsByRoom`) to enforce capacity across 200-record inserts, `.addError()` user feedback, and syncs `Hostel__c.Total_Occupied_Beds__c` & `Hostel_Request__c.Status__c = 'Allotted'`.
  ```apex
  Integer currentOccupied = room.Occupied_Beds__c != null ? Integer.valueOf(room.Occupied_Beds__c) : 0;
  Integer batchAdded = pendingBedsByRoom.containsKey(room.Id) ? pendingBedsByRoom.get(room.Id) : 0;
  Integer capacity = room.Capacity__c != null ? Integer.valueOf(room.Capacity__c) : 0;
  if (!allowOverride && (currentOccupied + batchAdded + 1) > capacity) {
      allot.Room__c.addError('Room ' + room.Name + ' is already at full capacity (' + capacity + ' beds).');
      continue;
  }
  pendingBedsByRoom.put(room.Id, batchAdded + 1);
  ```
- **E.4 SOQL (`HostelAnalyticsService`):** Demonstrates parent-to-child (`FROM Hostel__c` with nested `Rooms__r`), child-to-parent (`Student__r.Academic_Year__c`, `Room__r.Hostel__r.Name`), aggregate `COUNT(Id)` with `GROUP BY Room__r.Hostel__c`, and bind variables (`WHERE Status__c = :statusFilter`).
  ```apex
  for (AggregateResult ar : [
      SELECT Room__r.Hostel__c hostelId, COUNT(Id) allotmentTotal
      FROM Room_Allotment__c
      WHERE Status__c = :statusFilter
      GROUP BY Room__r.Hostel__c
  ]) {
      Id hId = (Id) ar.get('hostelId');
      if (summaryMap.containsKey(hId)) summaryMap.get(hId).activeAllotments = (Integer) ar.get('allotmentTotal');
  }
  ```
- **E.5 Asynchronous Apex & REST API:**
  - `AllotmentNotificationQueueable`: Enqueued after commit to create check-in Tasks asynchronously.
  - `WaitlistExpiryBatch` (`Database.Batchable<SObject>, Schedulable`): Expires stale requests in chunks of `Batch_Chunk_Size__c` (`200`).
  - `Hostel_Allotment_Event__e` + `HostelAllotmentEventTrigger`: Publishes confirmed bed allocations after commit.
  - `HostelAvailabilityRest` (`@RestResource(urlMapping='/v1/hostel/availability/*')`): `@HttpGet` REST endpoint returning live available beds per hostel as JSON.
  ```apex
  @HttpGet
  global static List<HostelAvailabilityResponse> getAvailability() {
      String codeParam = RestContext.request != null ? RestContext.request.requestURI.substringAfterLast('/') : '';
      List<Hostel__c> hostels = (String.isNotBlank(codeParam) && codeParam != 'availability')
          ? [SELECT Id, Name, Hostel_Code__c, Hostel_Type__c, (SELECT Room_Code__c, Name, Room_Tier__c, Capacity__c, Available_Beds__c FROM Rooms__r WHERE Maintenance_Status__c = 'Operational' AND Available_Beds__c > 0) FROM Hostel__c WHERE Hostel_Code__c = :codeParam]
          : [SELECT Id, Name, Hostel_Code__c, Hostel_Type__c, (SELECT Room_Code__c, Name, Room_Tier__c, Capacity__c, Available_Beds__c FROM Rooms__r WHERE Maintenance_Status__c = 'Operational' AND Available_Beds__c > 0) FROM Hostel__c];
      return buildResponse(hostels);
  }
  ```
- **E.6 Governor limits:** Salesforce's multi-tenant architecture enforces per-transaction limits (Synchronous: `100` SOQL, `150` DML, `10,000` DML rows, `10s` CPU, `6 MB` heap; Asynchronous Batch/Queueable: `200` SOQL, `150` DML, `10,000` DML rows, `60s` CPU, `12 MB` heap). Our `WaitlistExpiryBatch` uses configurable chunk size `200` (`Hostel_Rule_Config__mdt.Batch_Chunk_Size__c`) to balance throughput and stay well under the 200-SOQL / 60s-CPU async ceilings.
- **E.7 UML class diagram:** *(See Section 4 of [Solution Design Document](SOLUTION_DESIGN_DOCUMENT.md).)*

---

### Epic F: Testing and Analytical Problem Solving (6 marks)

**User stories covered:** `US-33` to `US-36` (Test Automation, Coverage Verification, Log Diagnostics, Root-Cause Analysis).

- **F.1 Test data factory and test classes:** `TestDataFactory` builds isolated Hostels, Rooms, Students (with unique random salts to avoid Duplicate Rule collisions), Requests, and Platform Test Users. Four test classes (`AllocationStrategyTest`, `RoomAllotmentTriggerTest`, `HostelAsyncAndRestTest`, `HostelRoomControllerTest`) cover positive paths, negative `.addError()` / `AuraHandledException` checks, **200-record bulk allotment**, and **`System.runAs(staffUser)`** FLS/CRUD enforcement.
- **F.2 Test results and code coverage (Primary Run ID `707bm00001gN2bW` / 2nd Org Run ID `707fj00001VOTkv`):** `12/12` tests passed (`100%` pass rate). Class coverage: `WaitlistExpiryBatch` (`100%`), `HostelConfigService` (`100%`), `HostelAnalyticsService` (`100%`), `AllocationStrategyFactory` (`100%`), `BaseAllocationStrategy` (`100%`), `HostelAllotmentEventTrigger` (`100%`), `RoomAllotmentTrigger` (`100%`), `HostelAvailabilityRest` (`97%`), `RoomAllotmentTriggerHandler` (`97%`), `SeniorityAllocationStrategy` (`95%`), `AllotmentNotificationQueueable` (`95%`), `TriggerControl` (`94%`), `HostelRoomController` (`93%`), `ExceptionAllocationStrategy` (`90%`). **Clean 2nd Org (`00Dfj00000uOnc1EAC`) Overall Coverage: `96%`** (lowest class: `90%`; primary org-wide shows `82%` only due to 15 unrelated pre-existing practice classes).
  - `[Paste Figure F-2: Developer Console Test Execution (12/12 Passed) & Code Coverage panel]`
- **F.3 Debug logs and flow debug:** Configured Trace Flag (`SFDC_DevConsole`), inspected execution timeline in Developer Console **Analysis Perspective (Log Inspector)**, and verified `Quick_Hostel_Request_Wizard` via Flow Builder **Debug**.
  - `[Paste Figure F-3a: Debug Log Trace Flag & Log Inspector | Figure F-3b: Flow Debug run]`
- **F.4 Root-cause analysis (defects fixed during build):**
  1. **Defect 1 — Stale Batch Requests Not Expiring:**
     - *Symptom:* `HostelAsyncAndRestTest.testWaitlistExpiryBatchAndSchedulable` failed (`Expected: Expired, Actual: Submitted`).
     - *How found:* Apex Test Runner assertion + Execution Log inspection.
     - *Root cause & Order of Execution:* During **Before-Save Flow (Step 3)**, `Hostel_Request_Before_Save_Routing` unconditionally assigned `$Record.Application_Date__c = {!$Flow.CurrentDate}`, overwriting the backdated `-45` day date on insert.
     - *Fix & Prevention:* Replaced unconditional assignment with formula `BLANKVALUE({!$Record.Application_Date__c}, {!$Flow.CurrentDate})` and enforced backdate regression coverage in `HostelAsyncAndRestTest`.
  2. **Defect 2 — Multi-DML State Transition Ignored in Test & Admin Bypass Masking Negative Checks:**
     - *Symptom:* `RoomAllotmentTriggerTest.testVacateDeleteUndeleteAndAutomationSwitch` returned `0` beds on re-activation, and `testNegativeOverCapacity...` allowed over-capacity insert when run as Admin.
     - *How found:* Test execution failure & `TriggerControl` state trace.
     - *Root cause & Order of Execution:* In **After-Update Trigger (Step 7)**, `TriggerControl.processedRecordEvents` held `AFTER_UPDATE:<id>` across distinct DML statements in the same transaction; separately, `Bypass_Hostel_Rules` assigned to Admin bypassed `addError()` in **Before-Insert Trigger (Step 2)**.
     - *Fix & Prevention:* Added `TriggerControl.reset()` between distinct test DML steps and `@TestVisible bypassPermissionOverride` to test both enforced and bypassed execution paths cleanly.

---

### Epic G: Web UI, Lightning Web Components and MVC (6 marks)

**User stories covered:** `US-37` to `US-40` (Live Room Availability UI, Strategy Recommendation, One-Click Allotment & Toast Refresh).

- **G.1 Component overview & placement:** `availableRoomsFinder` sits on `Hostel_Request_Record_Page` (right/main Lightning page region for `Hostel_Request__c`) and supports Home/App pages (`recordId` optional).
  - `[Paste Figure G-1: availableRoomsFinder LWC showing Strategy badge & Recommended pill]`
- **G.2 JavaScript, HTML & CSS:** Uses `@api recordId`, `@wire(getAvailableRooms, { requestId: '$recordId', roomTierFilter: '$selectedTier' })`, SLDS cards, conditional `lwc:if` directives, and custom `.recommended-pill` CSS styling.
  ```javascript
  @wire(getAvailableRooms, { requestId: '$recordId', roomTierFilter: '$selectedTier' })
  wiredRooms(result) {
      this.wiredRoomsResult = result;
      this.isLoading = false;
      if (result.data) { this.rooms = result.data; this.errorMessage = ''; }
      else if (result.error) { this.rooms = []; this.errorMessage = this.extractError(result.error); }
  }
  ```
- **G.3 Loading, empty and error states:** Renders `<lightning-spinner>` while `isLoading || isAllotting`, an SLDS empty-state dashed box (`isEmpty`) when no rooms match a tier filter, and an SLDS error alert (`errorMessage`) on Apex exceptions.
  - `[Paste Figure G-3: Empty State when filtering to unavailable Room Tier]`
- **G.4 Action with toast & refresh:** Clicking **Allot Room** calls `HostelRoomController.allotRoomToRequest`, dispatches `ShowToastEvent`, refreshes wired rows via `refreshApex(this.wiredRoomsResult)`, and updates the record page via `notifyRecordUpdateAvailable`.
  - `[Paste Figure G-4: Green Room Allotted Toast & Status automatically updated to Allotted]`
- **G.5 MVC mapping:** Model (`Hostel_Request__c`, `Room__c`, `Room_Allotment__c`), View (`availableRoomsFinder.html`, `availableRoomsFinder.css`), Controller (`availableRoomsFinder.js` + `HostelRoomController.cls`).

---

### Epic H: Custom Reporting and Analytics (5 marks)

**User stories covered:** `US-41` to `US-44` (Operational Reports, Occupancy Matrix, Executive Dynamic Dashboard).

- **H.1 Custom report types & 3 report formats (with real data):**
  - Created 4 Custom Report Types (`Hostel_Requests_CRT`, `Hostels_With_Rooms_CRT`, `Students_Hostel_Requests_CRT`, `Students_Room_Allotments_CRT`).
  - **Summary Report (`Requests_By_Status_Hostel_Summary`):** *Business question:* How many requests are in each lifecycle status and hostel, and what share are exceptions?
  - **Matrix Report (`Room_Occupancy_Matrix`):** *Business question:* How are capacity, occupied beds, and occupancy rate distributed across each Hostel × Room Tier?
  - **Joined Report (`Student Requests vs Allotments (Joined)`):** *Business question:* For each student, how do submitted applications compare side-by-side with active room allotments?
  - `[Paste Figure H-1a: Summary | Figure H-1b: Matrix | Figure H-1c: Joined Report]`
- **H.2 Bucket fields, cross filters, summary formulas, folder sharing & subscription:**
  - **Bucket Field:** `Seniority Priority Tier` (`Standard <40`, `Medium 40–70`, `High >=70`).
  - **Summary Formulas:** `Exception Rate %` (`Is_Exception_Request__c:SUM / RowCount`) and `Occupancy Rate %` (`Occupied_Beds__c:SUM / Capacity__c:SUM`).
  - **Cross Filter:** `Students With Requests (Cross Filter)` (`Hostel Students WITH Hostel Requests`).
  - **Folder Sharing & Subscription:** Shared `Campus Hostel Reports` & `Campus Hostel Dashboards` with `Hostel_Wardens_Group` (`Manage`) and `Chief_Warden` (`View`), and subscribed to weekly schedule.
  - `[Paste Figure H-2a: Bucket/Formula | Figure H-2b: Cross Filter | Figure H-2c: Folder Sharing & Subscription]`
- **H.3 Dashboard (`Hostel Operations Command Center`):**
  - **Gauge (`Occupied Beds vs Capacity Threshold`):** Green (`0–6`), Yellow (`6–14`), Red (`14–20`) — chosen for instant threshold monitoring.
  - **Donut (`Hostel Requests by Status`):** Chosen to show part-to-whole pipeline bottlenecks.
  - **Stacked Column (`Occupied Beds by Hostel & Tier`):** Chosen to compare total hostel occupancy alongside tier breakdown.
  - **Lightning Table (`Hostel Requests Ranked by Seniority`):** Chosen to list actionable high-priority rows sorted descending by `Seniority_Score__c`.
  - **Filter:** `Hostel` dropdown filtering all 4 widgets across North Horizon, East Blossom, Scholars PG, and South Maple.
  - `[Paste Figure H-3: Dashboard with Gauge color thresholds and Hostel filter]`
- **H.4 Dynamic dashboard seen by two users:** Configured as `LoggedInUser` (*"The dashboard viewer"*). Forecasts marked N/A (not applicable to custom-object Platform-license hostel domain).
  - `[Paste Figure H-4a: View as Test User A (sees all campus requests) | Figure H-4b: View as Test User B (sees only Warden-scoped requests)]`

---

### Epic I: Documentation, Presentation and Communication (5 marks)

- **I.1 Solution design document:** [SOLUTION_DESIGN_DOCUMENT.md](SOLUTION_DESIGN_DOCUMENT.md) (contains ERD, Security Access Matrix, Automation Inventory, Flow vs. Apex Decisions, UML Class Diagram, MVC Mapping).
- **I.2 Git repository, README & 2nd org Apex test run:**
  - Repository + README: https://github.com/koradavarun23/Campus-hostel-salesforce
  - Deployed to 2nd Developer Edition org (`00Dfj00000uOnc1EAC`, `potupureddyjashmine.23.cse.d631f1a10c3c@agentforce.com`) using `scripts/deploy-to-org.ps1` (`150/150` components + Lookup Filter) and executed `RunLocalTests` (`Test Run Id: 707fj00001VOTkv`: **`12/12` passed, `96%` Org-Wide Coverage, lowest class `90%`**).
  - `[Paste Figure I-2a: GitHub Repo & README | Figure I-2b: Passing Apex Test Run in 2nd Org]`
- **I.3 Demo video (unlisted):** `[Insert Unlisted Link]` — *(see Appendix D & [DEMO_VIDEO_SCRIPT.md](DEMO_VIDEO_SCRIPT.md) for all 9 step timestamps)*.
- **I.4 Technical questions (concise 2–3 line answers):**
  1. **Multi-tenancy & governor limits:** Salesforce shares compute/database resources across tenants, enforcing strict per-transaction governor limits (100 SOQL, 150 DML sync; 200 SOQL async) so no org monopolizes hardware. We respect these limits using bulkified collections/Maps, Before-Save Flows, and configurable batch chunk sizes (`200`).
  2. **Key relationship choice:** We used Master-Detail for `Hostel__c → Room__c` and `Student/Room → Room_Allotment__c` to unlock automatic Roll-Up Summaries (`Occupied_Beds__c`, `Total_Capacity__c`), while intentionally keeping `Hostel_Request__c` as a Lookup child so it retains independent `OwnerId`, Queues, Private OWD, and Sharing Rules.
  3. **Where we chose Flow over Apex:** We chose Before-Save/After-Save Flows for queue routing, check-in tasks, 48h SLA escalation, and guided Screen Flow intake because they are zero-code and maintainable; we chose Apex for cross-record in-memory bulk capacity checking across 200-row trigger batches, polymorphic OOP scoring, batch jobs, and REST integration.
  4. **How the security layers work:** Access layers evaluate from broad to narrow: Org/Profile/Permission Sets (`Warden_PSG`, `Hostel_Staff_Intake_PS`) gate object CRUD, FLS hides sensitive fields (`Guardian_Phone__c`), OWD (`Private`) locks records down, and Role Hierarchy + Criteria Sharing + Manual Sharing selectively reopen records horizontally and vertically.
  5. **One bug you fixed:** Our Before-Save Flow unconditionally stamped `Application_Date__c = Today`, wiping out backdated test dates and causing `WaitlistExpiryBatch` tests to fail; inspecting the execution order revealed Before-Save Flow (Step 3) ran before the batch query, which we fixed using `BLANKVALUE({!$Record.Application_Date__c}, {!$Flow.CurrentDate})`.

---

## 5. Testing

**Testing approach:** Declarative rules, Flows, and 2-tier Approvals were tested interactively in Lightning Experience across 4 persona accounts (`Admin`, `Test User A`, `Test User B`, `Test User C` via `Login As`). Bulk limits were validated via 200-record Anonymous Apex and Apex Test runs (`12/12` passing, `90%–100%` class coverage). Reports and Dynamic Dashboards were verified with real seeded records under both `Test User A` and `Test User B`.

| Test ID | Feature Tested | Input / Precondition | Expected Output | Status |
| :--- | :--- | :--- | :--- | :--- |
| **T-01** | Data Import Upsert & 0-Dup | `students.csv` (12) + `round2.csv` (5) by `Roll_Number__c` | 14 unique Students total, 0 duplicates created | Pass |
| **T-02** | Duplicate Rule Block | New Student `Aarav Sharma` (`4th Year`, new Roll No.) | Save blocked by `Hostel_Student_Duplicate_Check` | Pass |
| **T-03** | Security FLS & Insufficient Priv | Login As `Test User C`, view `Rohan Verma` & `REQ-0002` | `Guardian_Phone__c` hidden; `REQ-0002` returns Insufficient Privileges | Pass |
| **T-04** | Validation Rule & Bypass | Exception Request with 5-char justification (non-bypass) | Blocked with custom error on `Exception_Justification__c` | Pass |
| **T-05** | Screen Flow Utility Intake | Submit Exception via `Quick_Hostel_Request_Wizard` | Conditional fields appear; creates `Submitted` req in `Senior_Admin_Exception_Queue` | Pass |
| **T-06** | 2-Tier Approval + After-Save Flow | Submit & Approve Exception request with `Allotted_Room__c` | Record locks in review; Approval triggers `Room_Allotment__c` & Check-in `Task` | Pass |
| **T-07** | LWC Available Rooms & Toast | Click `Allot Room` on Sneha's request in `availableRoomsFinder` | Green toast fires; LWC refreshes; Request becomes `Allotted` | Pass |
| **T-08** | Apex Trigger Capacity/Gender | Insert allotment into full room or wrong-gender hostel | Trigger `.addError()` blocks DML with friendly error message | Pass |
| **T-09** | 200-Record Bulk Test | Insert & update 200 requests + 200 allotments | `200/200` routed & synced (`5/100` SOQL, `3/150` DML) | Pass |
| **T-10** | Dynamic Dashboard Viewer | Open `Hostel Operations Command Center` as User A vs User B | User A sees all campus requests; User B sees Warden-scoped subset | Pass |

`[Paste Screenshots below: T-01 input / T-01 output ... through ... T-10 input / T-10 output]`

**Apex tests and UAT:**
- **Primary Org Coverage:** `12/12` project tests passing (`100%`), class coverage `90%–100%` (lowest project class `ExceptionAllocationStrategy`: `90%`; org-wide `82%` including 15 unrelated pre-existing org classes).
- **Second Org Coverage (`I.2`):** **`96%` overall coverage**, lowest class **`90%`** (`ExceptionAllocationStrategy`), `12/12` passed (`Test Run Id: 707fj00001VOTkv`, Org ID `00Dfj00000uOnc1EAC`) — `[paste 2nd Org Test Execution & Coverage screenshot]`
- **200-Record Bulk Test:** `200/200` passed in both declarative (`5/100` SOQL) and Apex trigger bulk suites.
- **10 End-to-End UAT Cases:** Mapped to Video Timestamps (`UAT-01`..`UAT-10` — see [DEMO_VIDEO_SCRIPT.md](DEMO_VIDEO_SCRIPT.md)).

---

## 6. Advantages and Disadvantages

**Advantages:**
1. **Zero-Code Maintainability + Scalable OOP:** Wardens/Admins adjust capacity thresholds in Custom Metadata (`Hostel_Rule_Config__mdt`) or modify routing in Flow Builder without code deployments.
2. **Real-Time Capacity Accuracy:** Junction Roll-Up Summaries (`Room__c.Occupied_Beds__c`) combined with bulkified `RoomAllotmentTriggerHandler` prevent overbooking even under concurrent or bulk transactions.
3. **License Cost Efficiency:** Custom-object design runs cleanly on low-cost `Salesforce Platform` licenses for Wardens and Front-Desk Staff.

**Disadvantages and limitations:**
1. **Platform License Excludes Standard Service Cases:** Standard Case Assignment/Escalation rules cannot be used for Platform-license users; *handled* cleanly by building equivalent Queue routing + 48h Scheduled Path escalation on `Hostel_Request__c`.
2. **Grandparent Roll-Up Limitation:** Salesforce prohibits Roll-Up Summaries on `Hostel__c` directly summarizing `Room__c.Occupied_Beds__c` (already a RUS); *handled* cleanly via Aggregate SOQL sync in `RoomAllotmentTriggerHandler`.
3. **Two-Pass Metadata Deployment for Self-Referencing Lookup Filters:** Metadata API requires `Preferred_Hostel__c` to exist before `Allotted_Room__c`'s `$Source` Lookup Filter validates; *handled* via automated `scripts/deploy-to-org.ps1`.

---

## 7. Future Scope

- **Experience Cloud Student Portal & AI Chatbot:** Allow students to submit hostel requests, upload medical exception PDFs, and check live room status via Agentforce/Service Chat.
- **Predictive Occupancy Forecasting:** Use historical academic-year demand trends to predict hostel wing shortfalls before admissions open.
- **WhatsApp / SMS & Email Gateway Integration:** Send automated room allotment letters and checkout reminders via Twilio or Messaging APIs.
- **Hostel Fee & Mess Billing Module:** Integrate student hostel fee invoicing and automated scholarship/refund adjustments.

---

## 8. Conclusion

The **Campus Hostel Allotment Requests** CRM delivers an end-to-end, production-patterned Salesforce solution for **Brightpath EdTech Solutions**, uniting a 5-object relational data model, multi-tier security, declarative Flows & 2-tier Approvals, OOP & async Apex, a responsive LWC, and viewer-scoped analytics. Building, debugging, bulk-testing with 200 records, and deploying across two Developer Edition orgs provided hands-on mastery of the Salesforce Order of Execution, multi-tenant governor limits, security layers, and full-lifecycle SFDX DevOps. All features, tests, and documentation artifacts are verified and complete.

---

## 9. Appendix

### A. Object and Field Dictionary (Summary)
- **`Hostel__c`:** `Name` (Text), `Hostel_Code__c` (Ext ID/Unique), `Hostel_Type__c` (Picklist), `Location__c` (Text), `Warden_Email__c` (Email), `Total_Rooms__c` (RUS Count), `Total_Capacity__c` (RUS Sum), `Total_Occupied_Beds__c` (Number), `Occupancy_Percent__c` (Formula %).
- **`Room__c`:** `Name` (Text), `Room_Code__c` (Ext ID/Unique), `Hostel__c` (Master-Detail), `Floor__c` (Number), `Capacity__c` (Number), `Room_Tier__c` (Picklist), `Maintenance_Status__c` (Picklist), `Occupied_Beds__c` (RUS Count), `Available_Beds__c` (Formula), `Occupancy_Percent__c` (Formula %), `Availability_Status__c` (Formula Text).
- **`Hostel_Student__c`:** `Name` (Text), `Roll_Number__c` (Ext ID/Unique), `Email__c` (Email/Unique), `Gender__c` (Picklist), `Academic_Year__c` (Picklist), `Department__c` (Picklist), `Distance_From_Campus_km__c` (Number), `Guardian_Phone__c` (Phone/FLS Hidden), `Active_Allotments__c` (RUS Count), `Has_Active_Room__c` (Formula Checkbox).
- **`Hostel_Request__c`:** `Name` (AutoNumber `REQ-{0000}`), `RecordTypeId` (`Standard_Request`/`Seniority_Exception`), `Student__c` (Lookup), `Preferred_Hostel__c` (Lookup), `Allotted_Room__c` (Filtered Lookup), `Status__c` (Picklist), `Application_Date__c` (Date), `Preferred_Room_Tier__c` (Picklist), `Is_Exception_Request__c` (Checkbox), `Exception_Category__c` (Picklist), `Exception_Justification__c` (Long Text/FLS Hidden), `Exception_Approved_By__c` (User Lookup/FLS Hidden), `Seniority_Score__c` (Formula), `Priority_Band__c` (Formula).
- **`Room_Allotment__c`:** `Name` (AutoNumber `ALLOT-{0000}`), `Student__c` (Master-Detail), `Room__c` (Master-Detail), `Hostel_Request__c` (Lookup), `Allotment_Date__c` (Date), `Expected_Checkout_Date__c` (Date), `Status__c` (Picklist), `Exception_Override__c` (Checkbox), `Notes__c` (Long Text).

### B. Full-Size ERD
*(Embed full-resolution Schema Builder & Mermaid ERD image from [SOLUTION_DESIGN_DOCUMENT.md](SOLUTION_DESIGN_DOCUMENT.md).)*

### C. Code Listings & Validation Rule Formulas
- **Apex Classes & Triggers (`force-app/main/default/classes/` & `triggers/`):** `IRoomAllocationStrategy`, `BaseAllocationStrategy`, `SeniorityAllocationStrategy`, `ExceptionAllocationStrategy`, `AllocationStrategyFactory`, `HostelConfigService`, `TriggerControl`, `RoomAllotmentTrigger`, `RoomAllotmentTriggerHandler`, `HostelAllotmentEventTrigger`, `HostelAnalyticsService`, `AllotmentNotificationQueueable`, `WaitlistExpiryBatch`, `HostelAvailabilityRest`, `HostelRoomController`, `TestDataFactory`, `AllocationStrategyTest`, `RoomAllotmentTriggerTest`, `HostelAsyncAndRestTest`, `HostelRoomControllerTest`.
- **LWC (`force-app/main/default/lwc/availableRoomsFinder/`):** `availableRoomsFinder.js`, `availableRoomsFinder.html`, `availableRoomsFinder.css`, `availableRoomsFinder.js-meta.xml`.
- **Validation Rules:**
  - `Exception_Requires_Justification`: `(Is_Exception_Request__c || RecordType.DeveloperName = "Seniority_Exception") && (ISBLANK(TEXT(Exception_Category__c)) || LEN(TRIM(Exception_Justification__c)) < 20) && NOT($Permission.Bypass_Hostel_Rules)`
  - `Room_Capacity_Bounds`: `(Capacity__c < 1 || Capacity__c > 4) && NOT($Permission.Bypass_Hostel_Rules)`
  - `Prevent_Duplicate_Active_Allotment`: `ISNEW() && ISPICKVAL(Status__c, "Active") && Student__r.Active_Allotments__c >= 1 && NOT(Exception_Override__c) && NOT($Permission.Bypass_Hostel_Rules)`
  - `Checkout_After_Allotment`: `NOT(ISBLANK(Expected_Checkout_Date__c)) && Expected_Checkout_Date__c <= Allotment_Date__c && NOT($Permission.Bypass_Hostel_Rules)`

### D. Demo Video Link & UAT Timestamps
- **Unlisted Demo Video:** `[Insert Link]`
- **9 Steps & 10 UAT Cases:** `[Fill exact mm:ss timestamps after recording against docs/DEMO_VIDEO_SCRIPT.md]`

### E. References
- Salesforce Apex Developer Guide & Lightning Web Components Developer Guide (`developer.salesforce.com`)
- Salesforce Flow Builder & Order of Execution Documentation
- Salesforce Trailhead: Data Modeling, Data Security, Apex Triggers, Asynchronous Apex, Lightning Web Components Basics
