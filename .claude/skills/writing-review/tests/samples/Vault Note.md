## Cloud Inventory migration status

The migration of the AWS crawlers to the new scheduler is on track for Q1. 41 of 57 crawlers are migrated, 9 are in review and 7 are blocked on the IAM change, which is tracked in AWSINTS-4512 (owner: Hari, due 2027-01-15, status In Progress).

The blocked ones depend on the RBP flag. Once it ships, they can move.

Next step: Hari and Kat agree on the rollback plan before the holidays.

As noted above, 7 crawlers are blocked on the IAM change.
