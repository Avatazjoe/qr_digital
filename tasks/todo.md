# Task Management: qrdigital Bug Fixing & Hardening

## 1. Plan First: Root Cause Analysis
- [x] **403 Forbidden on POST**: `get_business()` fails if the user has no business or team membership.
- [x] **Frontend Rejection**: `CampaignsView.vue` toast message is generic and hides the real error.
- [x] **Pagination Warning**: Missing explicit `ordering` in ViewSet QuerySets.
- [x] **Database Error**: Missing `total_spent` column indicates migrations must be run.

## 2. Backend Fixes (Permissions & Data Flow)
- [x] Add explicit `.order_by('-created_at')` (or relevant field) to all QuerySets in `views.py`.
- [x] Update `IsBusinessStaff` to handle both `has_permission` and `has_object_permission`.
- [x] Implement robust error messaging in `BaseBusinessViewSet.get_business`.

## 3. Frontend Fixes (UX & Validation)
- [x] Update `CampaignsView.vue` to display real backend error messages from `error.response.data`.
- [x] Add loading states to all action buttons.

## 4. Verification & Sync (REQUIRED)
- [ ] **Sync Schema**: Run `python manage.py makemigrations dashboard && python manage.py migrate`.
- [ ] **Seed Data**: Run `python manage.py seed_data` to ensure the `admin` user has a business.
- [ ] **Test**: Create a campaign in the UI and verify no 403 occurs.
