# Create Employee Dicipline Type

> **Module:** `ssi_hr_dicipline`\
> **Model:** `hr.dicipline_type`\
> **Menu:** Human Resource > Configuration > Career > Employee Dicipline Types\
> **Actor:** user in group `Human Resource - Configurator / Employee Dicipline Type`

## Pre-Condition

- None.

## Flow

1. Open the **Human Resource > Configuration > Career > Employee Dicipline Types** menu.
2. Click the **New** button. **(14.0: "Create")**
3. Fill in the required fields:
   - **Name**: Enter the name.
   - **Code**: Enter a unique code, or fill with **/** to generate it later using the
     **Generate Code** button.
   - **Default Sanction Type**: Optionally select the sanction proposed on a Dicipline
     of this type.
4. Click **Save**.

## Post-Condition

- A new Employee Dicipline Type record is created and available for selection on a
  Dicipline record.
- **Default Sanction Type** is stored when it was filled in.
