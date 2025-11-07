# Listing Status Management Guide

## Available Listing Statuses

1. **PENDING** - Initial status when a listing is created
2. **APPROVED** - Listing has been approved by admin and is visible to buyers
3. **REJECTED** - Listing was rejected by admin (with reason)
4. **SOLD** - Listing has been sold
5. **EXPIRED** - Listing automatically expires after 90 days (if not sold)

## Who Can Change Listing Status

### 1. **Sellers** (Listing Owners)

Sellers can change status in the following ways:

#### Mark as Sold
- **Who**: Seller (owner of the listing)
- **When**: Only for listings with status = **APPROVED**
- **How**: 
  - Go to "My Listings" page
  - Click "Mark Sold" button next to approved listings
  - OR go to listing detail page and click "Mark as Sold" button
- **Result**: Status changes to **SOLD** and `sold_at` timestamp is recorded

#### Edit Listing (Resets to Pending)
- **Who**: Seller (owner of the listing)
- **When**: Only for listings with status = **PENDING** or **REJECTED**
- **How**: 
  - Go to "My Listings" page
  - Click "Edit" button
  - Make changes and submit
- **Result**: Status automatically resets to **PENDING** (requires admin re-approval)

#### Delete Listing
- **Who**: Seller (owner of the listing) or Admin
- **When**: Any time
- **How**: Click "Delete" button
- **Result**: Listing is permanently deleted

### 2. **Admins**

Admins can change status in the following ways:

#### Approve Listing
- **Who**: Admin only
- **When**: For listings with status = **PENDING**
- **How**: 
  - Go to Admin Dashboard → Manage Listings
  - Click "Approve" button
- **Result**: Status changes to **APPROVED**, listing becomes visible to buyers, `approved_at` timestamp is recorded

#### Reject Listing
- **Who**: Admin only
- **When**: For listings with status = **PENDING**
- **How**: 
  - Go to Admin Dashboard → Manage Listings
  - Click "Reject" button
  - Enter rejection reason (required)
- **Result**: Status changes to **REJECTED**, seller can see rejection reason and edit/resubmit

#### Delete Listing
- **Who**: Admin or Seller
- **When**: Any time
- **How**: Click "Delete" button in admin panel
- **Result**: Listing is permanently deleted

#### Mark as Sold
- **Who**: Admin (can also do this for any listing)
- **When**: For listings with status = **APPROVED**
- **How**: Same as seller - can mark any approved listing as sold

### 3. **System (Automatic)**

#### Expire Listing
- **Who**: System (automatic)
- **When**: After 90 days if listing is not sold
- **Result**: Status automatically changes to **EXPIRED**

## Status Flow Diagram

```
CREATE LISTING
    ↓
[PENDING] ←─── Edit (Seller) ───┐
    ↓                            │
    ├──→ Approve (Admin)         │
    │        ↓                   │
    │   [APPROVED]               │
    │        ↓                   │
    │   Mark Sold (Seller/Admin) │
    │        ↓                   │
    │     [SOLD]                 │
    │                            │
    └──→ Reject (Admin)          │
             ↓                   │
        [REJECTED] ──────────────┘
             ↓
        (After 90 days)
             ↓
        [EXPIRED]
```

## How to Change Status (Step-by-Step)

### For Sellers:

1. **To Mark Listing as Sold:**
   - Login to your account
   - Go to "My Listings" page
   - Find your approved listing
   - Click "Mark Sold" button
   - Confirm the action

2. **To Edit and Resubmit:**
   - Go to "My Listings" page
   - Find your pending or rejected listing
   - Click "Edit" button
   - Make necessary changes
   - Submit (status will reset to PENDING)

### For Admins:

1. **To Approve a Listing:**
   - Login as admin
   - Go to Admin Dashboard
   - Click "Manage Listings"
   - Filter by "Pending" status
   - Click "Approve" button next to listing

2. **To Reject a Listing:**
   - Go to Admin Dashboard → Manage Listings
   - Find pending listing
   - Click "Reject" button
   - Enter rejection reason
   - Submit

## Important Notes

- **Sellers cannot directly change status to APPROVED** - only admins can approve
- **Sellers cannot change status from SOLD** - once sold, it stays sold
- **Only APPROVED listings can be marked as SOLD**
- **Editing a listing resets status to PENDING** - requires admin re-approval
- **Rejected listings can be edited and resubmitted** by the seller
- **All status changes are logged** in the audit log (for admin actions)

## Status Visibility

- **PENDING**: Only visible to seller and admins
- **APPROVED**: Visible to all users (buyers can see and purchase)
- **REJECTED**: Only visible to seller and admins
- **SOLD**: Visible to all but marked as sold (no longer available for purchase)
- **EXPIRED**: Visible but marked as expired (no longer available)

