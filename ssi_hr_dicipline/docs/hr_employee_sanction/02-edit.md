# Edit Employee Sanction

> **Module:** `ssi_hr_dicipline`\
> **Model:** `hr.employee_sanction`\
> **Menu:** Human Resource > Career Management > Employee Sanctions\
> **Actor:** user in group _Employee Dicipline / User_\
> **State:** `open`\
> **Requires:** `ssi_hr_dicipline/hr_dicipline/05-approve`

## Pre-Condition

- **Record:** The Employee Sanction exists and its status is **Open**. It is created
  automatically when a Dicipline with a **Sanction Type** is done.
- **Access:** User is in group _Employee Dicipline / User_.

## Flow

1. Open the **Human Resource > Career Management > Employee Sanctions** menu.
2. Find and open the record to edit. The list shows the active sanctions by default;
   remove the **Active** filter to see every sanction.
3. Click the **Edit** button. **(14.0 only — the form opens directly editable on
   16.0+)**
4. Change **Date End**.
5. Click **Save**.

## Post-Condition

- **Date End** is updated and the change is logged in the chatter.
- Other fields stay read-only. The record cannot be created or deleted by hand.
