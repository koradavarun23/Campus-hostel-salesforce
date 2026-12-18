# Demo Video & UAT Voiceover Script (9 Mandatory Steps)

> **Reminder from Guidelines Page 5:** Confirm total target length with your trainer (`5–10 minutes` in guidelines vs. `15–20 minutes` in project doc). Record with **your own voiceover** showing the live org (`hostel-dev`) in Full Screen.

---

## 9-Step Demo Video Timeline & Script

### 1. Introduction (0:00 – 0:45)
- **On Screen:** Cover slide or App Launcher → **Campus Hostel CRM** Home page.
- **Voiceover:** *"Hello, I am [Your Name], Learner ID [Your ID]. Today I am presenting **Campus Hostel Allotment Requests** built on Salesforce Lightning CRM for **Brightpath EdTech Solutions**. The system solves manual hostel allocation delays by ranking student requests by seniority score and live bed availability, while enforcing documented Senior Administrator sign-off for medical or special exceptions."*

### 2. App Overview & Data Model (0:45 – 2:00)
- **On Screen:** App navigation tabs (`Hostels`, `Rooms`, `Hostel Students`, `Hostel Requests`, `Room Allotments`) → `Setup → Schema Builder` (showing 5 objects) → open `North Horizon Hostel` record (`Total Rooms`, `Total Capacity`, `Total Occupied Beds`, `Occupancy %`).
- **Voiceover:** Walk through the 5 custom objects (`Hostel__c`, `Room__c` Master-Detail, `Hostel_Student__c`, `Hostel_Request__c` AutoNumber `REQ-{0000}`, and `Room_Allotment__c` Junction Object `ALLOT-{0000}`), explaining Lookup Filters (`Allotted_Room__c`), Roll-Up Summaries, and zero-division formula guards.

### 3. User Interface & LWC (2:00 – 3:30)
- **On Screen:** Open a pending `Hostel Request` record → show **Path**, **Dynamic Forms**, Utility Bar (`Quick Hostel Request Wizard`), and **`Available Rooms Finder` LWC** on the right sidebar. Filter by Room Tier (show Empty State), clear filter, click **Allot Room** → show green **Toast**, refreshed beds, and Status becoming `Allotted` (**UAT-01, UAT-02, UAT-03**).
- **Voiceover:** Explain the MVC structure (`HostelRoomController.cls`, `availableRoomsFinder.js/html/css`), OOP `SeniorityAllocationStrategy` **Recommended** badge, loading/empty/error states, `ShowToastEvent`, and `refreshApex`.

### 4. Automation — Declarative & Apex (3:30 – 5:30)
- **On Screen:**
  - Trigger Validation Rule `Exception_Requires_Justification` by submitting a short exception justification (**UAT-04**).
  - Open **Utility Bar → Quick Request** Screen Flow → check `"Request Seniority / Special Exception?"` to show conditional visibility and submit a valid Exception Request (**UAT-05**).
  - Show `Hostel Request Before-Save Routing` (assigns `Senior Admin Exception Queue`), `Hostel Request After-Save Allotment` (with Fault Path), `Hostel Request 48h SLA Escalation Path`, `Expire Stale Hostel Requests Daily`, and `Hostel_Request_Approval` 2-Tier Approval (**UAT-06**).
  - Show `RoomAllotmentTriggerHandler` & `RoomAllotmentTrigger` blocking an over-capacity or gender-mismatched allotment (**UAT-07**).

### 5. Reports & Dynamic Dashboard (5:30 – 7:00)
- **On Screen:** Open **Reports → Campus Hostel Reports** (Summary with Bucket & Formula, Matrix with Occupancy Rate %, Cross-Filter, Joined Report) → open **Dashboards → Hostel Operations Command Center** → test the **Hostel** filter dropdown and highlight the Gauge color thresholds (**UAT-08**).
- **Voiceover:** Explain the business question each report answers and why Gauge, Donut, Stacked Column, and Ranked Table charts were selected.

### 6. Multi-Tier Security (7:00 – 8:15)
- **On Screen:** `Setup → Users` → **Login As `Test User A`** (open Dynamic Dashboard → sees all requests) → Log out → **Login As `Test User B`** (open Dynamic Dashboard → sees fewer Warden-scoped requests, and sees `REQ-0001` via Role Hierarchy) → Log out → **Login As `Test User C`** (open `Rohan Verma` → show `Guardian Phone` hidden via FLS; open `REQ-0002` URL → show **Insufficient Privileges**) (**UAT-09, UAT-10**).

### 7. Debugging & Testing (8:15 – 9:15)
- **On Screen:** Developer Console → **Tests** tab (`12/12` passed, `90%–100%` class coverage) → **Logs** tab → **Analysis Perspective (Log Inspector)** showing 200-record bulk test (`200/200` routed, `5/100` SOQL) → Flow Builder **Debug** run.

### 8. Highlights (9:15 – 9:45)
- **On Screen:** VS Code / GitHub repo showing OOP Strategy (`IRoomAllocationStrategy`, `BaseAllocationStrategy`), `Hostel_Rule_Config__mdt`, `Automation_Switch__c`, `WaitlistExpiryBatch`, `HostelAvailabilityRest`, and 2nd Org passing Apex test run.

### 9. Conclusion (9:45 – 10:00)
- **On Screen:** Return to `Campus Hostel CRM` Dashboard.
- **Voiceover:** *"That concludes the end-to-end walkthrough of Campus Hostel Allotment Requests. All milestones across Epics A through I have been built, bulk-tested with 200 records, verified in a second Developer Edition org, and documented. Thank you!"*

*(To expand to 15–20 minutes if your trainer prefers the longer format, step slowly through each Flow element, walk line-by-line through the Apex Trigger & OOP classes in VS Code, and execute all 10 UAT cases live end-to-end.)*
