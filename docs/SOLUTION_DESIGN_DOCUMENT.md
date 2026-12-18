# Solution Design Document: Campus Hostel Allotment Requests

**Client:** Brightpath EdTech Solutions · **Domain:** Ed-Tech & Education  
**Core Requirement:** Manage hostel room requests and allotments by seniority and availability, with documented exceptions by senior administrators.

---

## 1. Entity Relationship Diagram (ERD)

```mermaid
erDiagram
    HOSTEL__c ||--o{ ROOM__c : "Master-Detail (Hostel__c)"
    ROOM__c ||--o{ ROOM_ALLOTMENT__c : "Master-Detail (Room__c)"
    HOSTEL_STUDENT__c ||--o{ ROOM_ALLOTMENT__c : "Master-Detail (Student__c)"
    HOSTEL_STUDENT__c ||--o{ HOSTEL_REQUEST__c : "Lookup (Student__c)"
    HOSTEL__c ||--o{ HOSTEL_REQUEST__c : "Lookup (Preferred_Hostel__c)"
    ROOM__c ||--o{ HOSTEL_REQUEST__c : "Lookup Filtered (Allotted_Room__c)"
    HOSTEL_REQUEST__c ||--o{ ROOM_ALLOTMENT__c : "Lookup (Hostel_Request__c)"

    HOSTEL__c {
        text Name
        text Hostel_Code__c "External ID"
        picklist Hostel_Type__c
        summary Total_Rooms__c
        summary Total_Capacity__c
        number Total_Occupied_Beds__c
        formula Occupancy_Percent__c
    }
    ROOM__c {
        text Name
        text Room_Code__c "External ID"
        number Capacity__c
        picklist Room_Tier__c
        picklist Maintenance_Status__c
        summary Occupied_Beds__c
        formula Available_Beds__c
        formula Availability_Status__c
    }
    HOSTEL_STUDENT__c {
        text Name
        text Roll_Number__c "External ID"
        picklist Gender__c
        picklist Academic_Year__c
        number Distance_From_Campus_km__c
        phone Guardian_Phone__c "FLS Restricted"
        summary Active_Allotments__c
    }
    HOSTEL_REQUEST__c {
        autonumber Name "REQ-{0000}"
        recordtype RecordTypeId "Standard / Exception"
        picklist Status__c
        checkbox Is_Exception_Request__c
        picklist Exception_Category__c
        textarea Exception_Justification__c "FLS Restricted"
        formula Seniority_Score__c
        formula Priority_Band__c
    }
    ROOM_ALLOTMENT__c {
        autonumber Name "ALLOT-{0000}"
        date Allotment_Date__c
        picklist Status__c
        checkbox Exception_Override__c
    }
```

---

## 2. Security Access Matrix

| Persona / User | License | Profile | Role | Perm Sets / PSG | Hostel / Room | Hostel Student | Hostel Request | Room Allotment | Hidden Fields (FLS) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **System Admin** | Salesforce | System Administrator | Principal / Top | `Hostel_Admin_Full_Access` (`Bypass_Hostel_Rules`) | Full CRUD + View/Modify All | Full CRUD + View/Modify All | Full CRUD + View/Modify All | Full CRUD | None |
| **Test User A (Chief Warden)** | Salesforce | Standard User | `Chief_Warden` | `Hostel_Senior_Admin_PS` | Full CRUD + View/Modify All | Full CRUD + View/Modify All | Full CRUD + View/Modify All | Full CRUD | None |
| **Test User B (Warden)** | Salesforce Platform | Standard Platform User | `Hostel_Warden` | `Warden_PSG` (`Hostel_Warden_Ops_PS` + `Hostel_Warden_Analytics_PS`) | Read Only | R/C/E (no Delete) | R/C/E (no Delete) | R/C/E (no Delete) | None (`Guardian_Phone__c` Read-Only) |
| **Test User C (Front-Desk Staff)** | Salesforce Platform | Standard Platform User | `Hostel_Staff` | `Hostel_Staff_Intake_PS` | Read Only | Read, Create only | Read, Create only (`Standard_Request` only) | Read Only | `Guardian_Phone__c`, `Exception_Justification__c`, `Exception_Approved_By__c` |

**OWD & Sharing Rules:**
- `Hostel__c`: Public Read Only (`Room__c`: Controlled by Parent)
- `Hostel_Student__c`: Private (`Room_Allotment__c`: Controlled by Parent)
- `Hostel_Request__c`: Private + Role Hierarchy (`Chief_Warden → Hostel_Warden → Hostel_Staff`) + Criteria-Based Sharing Rule (`Status__c = Submitted, Under Review` → Read/Write to `Hostel_Wardens_Group`) + Manual Sharing available.

---

## 3. Automation Inventory & Flow vs. Apex Decisions

| Automation | Type | Object / Trigger | Decision Justification (Flow vs. Apex) |
| :--- | :--- | :--- | :--- |
| `Exception_Requires_Justification`, `Room_Capacity_Bounds`, `Prevent_Duplicate_Active_Allotment`, `Checkout_After_Allotment` | Validation Rules | Request, Room, Allotment | Declarative single-record checks with `$Permission.Bypass_Hostel_Rules`. |
| `Hostel_Request_Before_Save_Routing` | Record-Triggered Flow (Before-Save) | `Hostel_Request__c` | **Flow chosen:** Zero-DML same-record routing to `Warden_Review_Queue` or `Senior_Admin_Exception_Queue`. |
| `Hostel_Request_After_Save_Allotment` | Record-Triggered Flow (After-Save + Fault Path) | `Hostel_Request__c` | **Flow chosen:** Declarative creation of `Room_Allotment__c` & Check-In `Task` on approval. |
| `Hostel_Request_SLA_Escalation_Path` | Scheduled Path (48h) | `Hostel_Request__c` | **Flow chosen:** Native declarative time-based SLA escalation. |
| `Expire_Stale_Hostel_Requests_Daily` | Scheduled Flow | `Hostel_Request__c` | **Flow chosen:** Simple daily cleanup for stale requests. |
| `Quick_Hostel_Request_Wizard` | Screen Flow | Utility Bar | **Flow chosen:** Guided intake with conditional exception fields & fault screen. |
| `Hostel_Request_Approval` | 2-Tier Approval Process | `Hostel_Request__c` | **Approval Process:** Native record locking, step routing, and approval audit history. |
| `RoomAllotmentTrigger` + `RoomAllotmentTriggerHandler` | Apex Trigger & Handler | `Room_Allotment__c` | **Apex chosen:** Complex cross-record in-memory bulk bed-capacity tracking across 200-row batches, Roll-Up sync to grandparent `Hostel__c`, Platform Event publish, and Queueable dispatch. |
| `SeniorityAllocationStrategy` / `ExceptionAllocationStrategy` | OOP Apex Strategy | Apex Service / LWC | **Apex chosen:** Polymorphic room scoring and LWC integration. |
| `WaitlistExpiryBatch` & `HostelAvailabilityRest` | Batch/Schedulable & REST API | Apex Async / Integration | **Apex chosen:** High-volume batch processing (`200` chunk) and external REST JSON endpoint. |

---

## 4. OOP UML Class Diagram & LWC MVC Mapping

```mermaid
classDiagram
    class IRoomAllocationStrategy {
        <<interface>>
        +selectBestRoom(request, student, candidateRooms) Room__c
        +getStrategyName() String
    }
    class BaseAllocationStrategy {
        <<abstract>>
        +isGenderCompatible(hostelType, studentGender) Boolean
        #isRoomEligible(room, student, allowOverbooking) Boolean
        #scoreCandidate(room, preferredTier, priorityTier) Integer
    }
    class SeniorityAllocationStrategy {
        +selectBestRoom(request, student, candidateRooms) Room__c
        +getStrategyName() String
    }
    class ExceptionAllocationStrategy {
        +selectBestRoom(request, student, candidateRooms) Room__c
        +getStrategyName() String
    }
    class AllocationStrategyFactory {
        +getStrategy(request) IRoomAllocationStrategy
    }
    IRoomAllocationStrategy <|.. BaseAllocationStrategy
    BaseAllocationStrategy <|-- SeniorityAllocationStrategy
    BaseAllocationStrategy <|-- ExceptionAllocationStrategy
    AllocationStrategyFactory ..> IRoomAllocationStrategy : instantiates
```

- **LWC MVC Mapping (`availableRoomsFinder`):**
  - **Model:** `Room__c`, `Room_Allotment__c`, `Hostel_Request__c`, `Hostel_Rule_Config__mdt`
  - **View:** `availableRoomsFinder.html`, `availableRoomsFinder.css`
  - **Controller:** `availableRoomsFinder.js` (Client Controller) + `HostelRoomController.cls` (Server Controller)
