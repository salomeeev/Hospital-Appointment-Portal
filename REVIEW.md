# Home Page Update Request – Display All Available Medical Departments

## Objective

The current Home page only displays **4 medical departments**:

- Cardiology
- Pediatrics
- Orthopedics
- Neurology

However, the database already contains additional departments. The Home page must dynamically showcase **every available department** instead of limiting the display to only four.

---

## Required Changes

### 1. Display All Departments

Replace the current hardcoded department cards with cards for **all departments available in the system/database**.

The Home page should include:

- Cardiology
- Pediatrics
- Orthopedics
- Neurology
- Psychiatry
- Ophthalmology
- Dermatology
- General Medicine

If additional departments are added in the future, they should automatically appear without requiring code changes.

---

### 2. Dynamic Department Cards

The department section must be generated dynamically from the database (Doctor model) by retrieving unique departments instead of manually creating cards.

Example:

- Fetch distinct department names.
- Display one card for each department.
- No hardcoded HTML for department cards.

---

### 3. Consistent Card Design

Every department card must follow the exact same design style as the existing ones.

Each card should contain:

- Department Icon
- Department Name
- Short Description (2–3 lines)
- Same card size
- Same padding
- Same border radius
- Same shadow
- Same hover animation
- Same typography
- Same spacing

The new cards should blend seamlessly with the existing UI.

---

### 4. Department Icons

Assign a suitable Bootstrap icon (or Font Awesome icon) for every department.

Suggested icons:

| Department | Icon |
|------------|------|
| Cardiology | Heart Pulse |
| Pediatrics | Baby |
| Orthopedics | Bone |
| Neurology | Brain |
| Psychiatry | Person / Mental Health |
| Ophthalmology | Eye |
| Dermatology | Shield / Skin |
| General Medicine | Hospital / Stethoscope |

Icons should have the same size and styling as the existing department cards.

---

### 5. Professional Department Descriptions

Add concise healthcare-related descriptions beneath each department.

Example descriptions:

**Cardiology**
Heart checkups, ECG services, cardiovascular diagnosis, and advanced cardiac care.

**Pediatrics**
Child wellness, vaccinations, growth monitoring, and pediatric treatments.

**Orthopedics**
Bone, joint, muscle, spine, and sports injury care.

**Neurology**
Brain, nervous system, neurological disorders, and diagnostics.

**Psychiatry**
Mental health counseling, behavioral therapy, stress management, and psychiatric care.

**Ophthalmology**
Comprehensive eye examinations, vision correction, glaucoma, and retinal care.

**Dermatology**
Skin, hair, nail treatments, cosmetic dermatology, and allergy management.

**General Medicine**
Routine health checkups, preventive care, diagnosis, and treatment of common illnesses.

---

### 6. Responsive Grid Layout

Maintain a fully responsive Bootstrap grid.

Recommended layout:

- Desktop: 4 cards per row
- Large Tablet: 3 cards per row
- Tablet: 2 cards per row
- Mobile: 1 card per row

Cards should automatically wrap onto the next row while maintaining equal spacing and alignment.

---

### 7. Future Scalability

The department section must be scalable.

If an administrator adds a new department in the Django Admin panel, it should automatically appear on the Home page without modifying the frontend code.

---

## Expected Result

The "Our Medical Departments" section should become a dynamic, database-driven showcase displaying **all available medical departments** with professional icons, descriptions, responsive cards, and a clean modern layout while preserving the existing UI design and user experience.