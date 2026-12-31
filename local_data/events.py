"""Representative event fixtures."""

EVENTS = [
    # The Healer Family
    # Bandit and Chilli Bedroom
    {
        "event_id": "event-0f9dae44-ea07-5bb0-aead-1d1b800faafe",
        "event_type": "completion",
        "event_pressure": "resolved",
        "name": "Family bedrooms reset",
        "description": (
            "Both occupied bedrooms were returned to a comfortable state. "
            "An older completion, now beyond the outer maintenance window."
        ),
        "household_id": "household-8a2d161e-e124-59d5-8a72-a812c10d1e83",
        "space_id": "space-3c4d5e6f-7g8h-9i0j-1k2l-3m4n5o6p7q8r",
        "subject_id": "activity-bb2fa043-699e-5725-89aa-e36476cd23f3",
        "occurrence_id": "occurrence-ca3b0bab-4a1a-5bf6-835f-6617a1fb6f42",
        "created": "2026-12-20T10:20:00+10:00",
        "created_by": "member-7g8h9i0j-1k2l-3m4n-5o6p-7q8r9s0t1u2v",
        "member_id": "member-7g8h9i0j-1k2l-3m4n-5o6p-7q8r9s0t1u2v",
        "occurred": "2026-12-20T10:15:00+10:00",
    },
    # Bluey and Bingo's Bedroom
    {
        "event_id": "event-d425a873-dda5-51f8-b909-784c43963927",
        "event_type": "completion",
        "event_pressure": "resolved",
        "name": "Family bedrooms reset",
        "description": (
            "Both occupied bedrooms were returned to a comfortable state. "
            "An older completion, now beyond the outer maintenance window."
        ),
        "household_id": "household-8a2d161e-e124-59d5-8a72-a812c10d1e83",
        "space_id": "space-4d5e6f7g-8h9i-0j1k-2l3m-4n5o6p7q8r9s",
        "subject_id": "activity-bb2fa043-699e-5725-89aa-e36476cd23f3",
        "occurrence_id": "occurrence-ca3b0bab-4a1a-5bf6-835f-6617a1fb6f42",
        "created": "2026-12-20T10:20:00+10:00",
        "created_by": "member-7g8h9i0j-1k2l-3m4n-5o6p-7q8r9s0t1u2v",
        "member_id": "member-7g8h9i0j-1k2l-3m4n-5o6p-7q8r9s0t1u2v",
        "occurred": "2026-12-20T10:15:00+10:00",
    },
    # Kitchen
    {
        "event_id": "event-76fa93f8-be50-5fba-9eca-ec063f7ee1c0",
        "event_type": "completion",
        "event_pressure": "resolved",
        "name": "Kitchen and dining room reset",
        "description": "The rooms were ready before the Christmas gathering.",
        "household_id": "household-8a2d161e-e124-59d5-8a72-a812c10d1e83",
        "space_id": "space-7g8h9i0j-1k2l-3m4n-5o6p-7q8r9s0t1u2v",
        "subject_id": "activity-e4f28848-511b-560f-987c-2c397aa150b1",
        "occurrence_id": "occurrence-02852c1b-460b-524e-97e0-11dd54c60d8f",
        "created": "2026-12-24T11:05:00+10:00",
        "created_by": "member-1a2b3c4d-5e6f-7g8h-9i0j-1k2l3m4n5o6p",
        "member_id": "member-1a2b3c4d-5e6f-7g8h-9i0j-1k2l3m4n5o6p",
        "occurred": "2026-12-24T11:00:00+10:00",
    },
    # Dining Room
    {
        "event_id": "event-a06401f2-b1ca-5250-b615-117804f38e2c",
        "event_type": "completion",
        "event_pressure": "resolved",
        "name": "Kitchen and dining room reset",
        "description": "The rooms were ready before the Christmas gathering.",
        "household_id": "household-8a2d161e-e124-59d5-8a72-a812c10d1e83",
        "space_id": "space-0j1k2l3m-4n5o-6p7q-8r9s-0t1u2v3w4x5y",
        "subject_id": "activity-e4f28848-511b-560f-987c-2c397aa150b1",
        "occurrence_id": "occurrence-02852c1b-460b-524e-97e0-11dd54c60d8f",
        "created": "2026-12-24T11:05:00+10:00",
        "created_by": "member-1a2b3c4d-5e6f-7g8h-9i0j-1k2l3m4n5o6p",
        "member_id": "member-1a2b3c4d-5e6f-7g8h-9i0j-1k2l3m4n5o6p",
        "occurred": "2026-12-24T11:00:00+10:00",
    },
    # Bathroom
    {
        "event_id": "event-bea6ce99-b820-53b6-8a6a-856f3b619995",
        "event_type": "observation",
        "event_pressure": "pending",
        "name": "Bathroom tap leaking",
        "description": (
            "Water continues to drip when the tap is closed. A repair is "
            "needed."
        ),
        "household_id": "household-8a2d161e-e124-59d5-8a72-a812c10d1e83",
        "space_id": "space-4n5o6p7q-8r9s-0t1u-2v3w-4x5y6z7a8b9c",
        "created": "2026-12-27T09:25:00+10:00",
        "created_by": "member-7g8h9i0j-1k2l-3m4n-5o6p-7q8r9s0t1u2v",
        "occurred": "2026-12-27T09:20:00+10:00",
    },
    # Playroom
    {
        "event_id": "event-985d28e5-67d5-5599-a8a0-0b06cc071de7",
        "event_type": "completion",
        "event_pressure": "resolved",
        "name": "Family play spaces reset",
        "description": "Toys and books are back in their usual places.",
        "household_id": "household-8a2d161e-e124-59d5-8a72-a812c10d1e83",
        "space_id": "space-1k2l3m4n-5o6p-7q8r-9s0t-1u2v3w4x5y6z",
        "subject_id": "activity-beabe3f3-2baa-562f-8307-d4c7d192cbd9",
        "occurrence_id": "occurrence-07653986-5335-5c05-9ccd-44a660fa7386",
        "created": "2026-12-28T16:05:00+10:00",
        "created_by": "member-1a2b3c4d-5e6f-7g8h-9i0j-1k2l3m4n5o6p",
        "member_id": "member-1a2b3c4d-5e6f-7g8h-9i0j-1k2l3m4n5o6p",
        "occurred": "2026-12-28T16:00:00+10:00",
    },
    # Sun Room
    {
        "event_id": "event-68d4025f-a5bc-540d-8b75-d89c03835b32",
        "event_type": "completion",
        "event_pressure": "resolved",
        "name": "Family play spaces reset",
        "description": "Toys and books are back in their usual places.",
        "household_id": "household-8a2d161e-e124-59d5-8a72-a812c10d1e83",
        "space_id": "space-8r9s0t1u-2v3w-4x5y-6z7a-8b9c0d1e2f3g",
        "subject_id": "activity-beabe3f3-2baa-562f-8307-d4c7d192cbd9",
        "occurrence_id": "occurrence-07653986-5335-5c05-9ccd-44a660fa7386",
        "created": "2026-12-28T16:05:00+10:00",
        "created_by": "member-1a2b3c4d-5e6f-7g8h-9i0j-1k2l3m4n5o6p",
        "member_id": "member-1a2b3c4d-5e6f-7g8h-9i0j-1k2l3m4n5o6p",
        "occurred": "2026-12-28T16:00:00+10:00",
    },
    # Bathroom
    {
        "event_id": "event-5bf5e224-c1ef-53a3-8480-da18709e4c6d",
        "event_type": "completion",
        "event_pressure": "resolved",
        "name": "Bathrooms refreshed",
        "description": (
            "Both bathrooms were cleaned; the previously reported dripping "
            "tap was still unresolved."
        ),
        "household_id": "household-8a2d161e-e124-59d5-8a72-a812c10d1e83",
        "space_id": "space-4n5o6p7q-8r9s-0t1u-2v3w-4x5y6z7a8b9c",
        "subject_id": "activity-7a0351ac-8c7f-5b46-a20d-38ad71a2094b",
        "occurrence_id": "occurrence-682da5ad-21f0-5cdd-809f-8a14cd1da735",
        "created": "2026-12-29T10:35:00+10:00",
        "created_by": "member-7g8h9i0j-1k2l-3m4n-5o6p-7q8r9s0t1u2v",
        "member_id": "member-7g8h9i0j-1k2l-3m4n-5o6p-7q8r9s0t1u2v",
        "occurred": "2026-12-29T10:30:00+10:00",
    },
    # Half Bathroom
    {
        "event_id": "event-41d42209-85b8-58b1-9d38-ac3fc389a871",
        "event_type": "completion",
        "event_pressure": "resolved",
        "name": "Bathrooms refreshed",
        "description": (
            "Both bathrooms were cleaned; the previously reported dripping "
            "tap was still unresolved."
        ),
        "household_id": "household-8a2d161e-e124-59d5-8a72-a812c10d1e83",
        "space_id": "space-5o6p7q8r-9s0t-1u2v-3w4x-5y6z7a8b9c0d",
        "subject_id": "activity-7a0351ac-8c7f-5b46-a20d-38ad71a2094b",
        "occurrence_id": "occurrence-682da5ad-21f0-5cdd-809f-8a14cd1da735",
        "created": "2026-12-29T10:35:00+10:00",
        "created_by": "member-7g8h9i0j-1k2l-3m4n-5o6p-7q8r9s0t1u2v",
        "member_id": "member-7g8h9i0j-1k2l-3m4n-5o6p-7q8r9s0t1u2v",
        "occurred": "2026-12-29T10:30:00+10:00",
    },
    # Bathroom
    {
        "event_id": "event-60bf0864-190d-578d-8db3-4daa26aa8963",
        "event_type": "completion",
        "event_pressure": "resolved",
        "name": "Bathroom tap repaired",
        "description": (
            "The reported leak has been resolved. This is a repair, not "
            "another completion of the bathroom cleaning activity."
        ),
        "household_id": "household-8a2d161e-e124-59d5-8a72-a812c10d1e83",
        "space_id": "space-4n5o6p7q-8r9s-0t1u-2v3w-4x5y6z7a8b9c",
        "linked_event_id": "event-bea6ce99-b820-53b6-8a6a-856f3b619995",
        "created": "2026-12-30T10:05:00+10:00",
        "created_by": "member-1a2b3c4d-5e6f-7g8h-9i0j-1k2l3m4n5o6p",
        "member_id": "member-1a2b3c4d-5e6f-7g8h-9i0j-1k2l3m4n5o6p",
        "occurred": "2026-12-30T10:00:00+10:00",
    },
    {
        "event_id": "event-7b0d60b7-7288-5fe1-a393-055619f7ab5a",
        "event_type": "calendar",
        "event_pressure": "ephemeral",
        "name": "Overnight guests arrived",
        "description": (
            "The planned visit took place. Preparation and recovery dates "
            "are supplied by the referenced calendar entry."
        ),
        "household_id": "household-8a2d161e-e124-59d5-8a72-a812c10d1e83",
        "subject_id": "calendar-9c95e6bf-661a-5276-a954-63e8b46ad278",
        "created": "2026-12-30T15:05:00+10:00",
        "created_by": "member-7g8h9i0j-1k2l-3m4n-5o6p-7q8r9s0t1u2v",
        "occurred": "2026-12-30T15:00:00+10:00",
    },
    # Laundry Room
    {
        "event_id": "event-98be5820-e116-571d-acb4-ba41e6925bd0",
        "event_type": "observation",
        "event_pressure": "pending",
        "name": "Laundry backlog",
        "description": "Several loads remain unfinished after the holidays.",
        "household_id": "household-8a2d161e-e124-59d5-8a72-a812c10d1e83",
        "space_id": "space-7q8r9s0t-1u2v-3w4x-5y6z-7a8b9c0d1e2f",
        "subject_id": "activity-2c572922-f599-5f10-a8ca-1c186d5a7556",
        "created": "2026-12-31T11:05:00+10:00",
        "created_by": "member-7g8h9i0j-1k2l-3m4n-5o6p-7q8r9s0t1u2v",
        "occurred": "2026-12-31T11:00:00+10:00",
    },
    # Spare Bedroom
    {
        "event_id": "event-3e26bb92-a369-554b-b674-37210033b2d8",
        "event_type": "observation",
        "event_pressure": "opportunity",
        "name": "Spare bedroom storage could be improved",
        "description": (
            "A better arrangement of the spare room storage would be "
            "useful, but nothing is urgently wrong."
        ),
        "household_id": "household-8a2d161e-e124-59d5-8a72-a812c10d1e83",
        "space_id": "space-5e6f7g8h-9i0j-1k2l-3m4n-5o6p7q8r9s0t",
        "subject_id": "activity-6fb21a13-59bc-576d-8666-86e102f59e21",
        "created": "2026-12-31T12:05:00+10:00",
        "created_by": "member-1a2b3c4d-5e6f-7g8h-9i0j-1k2l3m4n5o6p",
        "occurred": "2026-12-31T12:00:00+10:00",
    },
    # Foyer
    {
        "event_id": "event-ca9ba046-a36b-51d2-aadf-dbe7f679d9ff",
        "event_type": "observation",
        "event_pressure": "ephemeral",
        "name": "Muddy footprints in the foyer",
        "description": (
            "Recent wet weather has increased the amount of dirt brought "
            "indoors."
        ),
        "household_id": "household-8a2d161e-e124-59d5-8a72-a812c10d1e83",
        "space_id": "space-0t1u2v3w-4x5y-6z7a-8b9c-0d1e2f3g4h5i",
        "created": "2026-12-31T17:05:00+10:00",
        "duration": "P2D",
        "created_by": "member-1a2b3c4d-5e6f-7g8h-9i0j-1k2l3m4n5o6p",
        "occurred": "2026-12-31T17:00:00+10:00",
    },
    # Kitchen
    {
        "event_id": "event-a733766a-1e03-59a0-90d2-13a696ac996e",
        "event_type": "completion",
        "event_pressure": "resolved",
        "name": "Kitchen and dining room reset",
        "description": (
            "A new completion of the same activity, recorded on behalf of "
            "the person who carried it out."
        ),
        "household_id": "household-8a2d161e-e124-59d5-8a72-a812c10d1e83",
        "space_id": "space-7g8h9i0j-1k2l-3m4n-5o6p-7q8r9s0t1u2v",
        "subject_id": "activity-e4f28848-511b-560f-987c-2c397aa150b1",
        "occurrence_id": "occurrence-56950e84-338e-59b4-b462-8fccfd5c1ded",
        "created": "2026-12-31T18:05:00+10:00",
        "created_by": "member-1a2b3c4d-5e6f-7g8h-9i0j-1k2l3m4n5o6p",
        "member_id": "member-7g8h9i0j-1k2l-3m4n-5o6p-7q8r9s0t1u2v",
        "occurred": "2026-12-31T18:00:00+10:00",
    },
    # Dining Room
    {
        "event_id": "event-5503c70a-d3ea-5825-9343-9a2f99f755a6",
        "event_type": "completion",
        "event_pressure": "resolved",
        "name": "Kitchen and dining room reset",
        "description": (
            "A new completion of the same activity, recorded on behalf of "
            "the person who carried it out."
        ),
        "household_id": "household-8a2d161e-e124-59d5-8a72-a812c10d1e83",
        "space_id": "space-0j1k2l3m-4n5o-6p7q-8r9s-0t1u2v3w4x5y",
        "subject_id": "activity-e4f28848-511b-560f-987c-2c397aa150b1",
        "occurrence_id": "occurrence-56950e84-338e-59b4-b462-8fccfd5c1ded",
        "created": "2026-12-31T18:05:00+10:00",
        "created_by": "member-1a2b3c4d-5e6f-7g8h-9i0j-1k2l3m4n5o6p",
        "member_id": "member-7g8h9i0j-1k2l-3m4n-5o6p-7q8r9s0t1u2v",
        "occurred": "2026-12-31T18:00:00+10:00",
    },
    # Backyard
    {
        "event_id": "event-1d908b19-670d-5dc2-8596-2e366eb1d300",
        "event_type": "calendar",
        "event_pressure": "ephemeral",
        "name": "Wet weekend forecast",
        "description": (
            "A period of wet weather is anticipated around the weekend. It "
            "may temporarily change outdoor priorities."
        ),
        "household_id": "household-8a2d161e-e124-59d5-8a72-a812c10d1e83",
        "space_id": "space-1a2b3c4d-5e6f-7g8h-9i0j-1k2l3m4n5o6p",
        "created": "2026-12-31T19:00:00+10:00",
        "duration": "P4D",
        "created_by": "member-7g8h9i0j-1k2l-3m4n-5o6p-7q8r9s0t1u2v",
        "occurred": "2027-01-02T12:00:00+10:00",
    },
    # Dining Room
    {
        "event_id": "event-194970c5-ecb3-5f67-ab72-83a59e6457cb",
        "event_type": "completion",
        "event_pressure": "resolved",
        "name": "Dining table wiped",
        "description": (
            "A small piece of spontaneous work with no defined activity. It "
            "does not imply a full reset of the kitchen and dining room."
        ),
        "household_id": "household-8a2d161e-e124-59d5-8a72-a812c10d1e83",
        "space_id": "space-0j1k2l3m-4n5o-6p7q-8r9s-0t1u2v3w4x5y",
        "created": "2027-01-01T09:05:00+10:00",
        "created_by": "member-1a2b3c4d-5e6f-7g8h-9i0j-1k2l3m4n5o6p",
        "member_id": "member-1a2b3c4d-5e6f-7g8h-9i0j-1k2l3m4n5o6p",
        "occurred": "2027-01-01T09:00:00+10:00",
    },
    {
        "event_id": "event-8e0b8d06-d4f9-540c-bdad-8e72d31edfe9",
        "event_type": "completion",
        "event_pressure": "resolved",
        "name": "Household supplies checked",
        "description": (
            "The supplies were checked recently; the exact occurrence time "
            "was not recorded."
        ),
        "household_id": "household-8a2d161e-e124-59d5-8a72-a812c10d1e83",
        "subject_id": "activity-1c1fd8d9-1c75-58be-b384-082e23e10b32",
        "created": "2027-01-01T10:30:00+10:00",
        "created_by": "member-7g8h9i0j-1k2l-3m4n-5o6p-7q8r9s0t1u2v",
        "member_id": "member-7g8h9i0j-1k2l-3m4n-5o6p-7q8r9s0t1u2v",
        "occurred": None,
    },
    # Kitchen
    {
        "event_id": "event-9aaed4e0-a920-5c40-9af1-a275b3fe2c68",
        "event_type": "completion",
        "event_pressure": "resolved",
        "name": "Kitchen reset (logged later)",
        "description": (
            "Only the kitchen was reset. Logged after a newer full "
            "completion, so this record should not replace the most recent "
            "effective completion."
        ),
        "household_id": "household-8a2d161e-e124-59d5-8a72-a812c10d1e83",
        "space_id": "space-7g8h9i0j-1k2l-3m4n-5o6p-7q8r9s0t1u2v",
        "subject_id": "activity-e4f28848-511b-560f-987c-2c397aa150b1",
        "created": "2027-01-01T10:35:00+10:00",
        "created_by": "member-7g8h9i0j-1k2l-3m4n-5o6p-7q8r9s0t1u2v",
        "member_id": "member-7g8h9i0j-1k2l-3m4n-5o6p-7q8r9s0t1u2v",
        "occurred": "2026-12-30T08:30:00+10:00",
    },
    # The Addams Family
    # Wednesday's Bedroom
    {
        "event_id": "event-6e9d6752-6c1a-5197-a033-1489b3738375",
        "event_type": "completion",
        "event_pressure": "resolved",
        "name": "Wednesday's desk tidied",
        "description": (
            "Historical work by a member who was active when the event "
            "occurred but has since left the household."
        ),
        "household_id": "household-2af2-90d3-5efd-9c3e-1f2b4c5d6e7f",
        "space_id": "space-7009b378-ed51-5ba7-aa32-d01457244210",
        "created": "2025-08-15T10:05:00-04:00",
        "created_by": "member-9s0t1u2v-3w4x-5y6z-7a8b-9c0d1e2f3g4h",
        "member_id": "member-9s0t1u2v-3w4x-5y6z-7a8b-9c0d1e2f3g4h",
        "occurred": "2025-08-15T10:00:00-04:00",
    },
    {
        "event_id": "event-3438a1fb-6324-5598-bc14-49856e30e0db",
        "event_type": "system",
        "event_pressure": "neutral",
        "name": "Household journal enabled",
        "description": (
            "A neutral system record, unrelated to household maintenance "
            "pressure."
        ),
        "household_id": "household-2af2-90d3-5efd-9c3e-1f2b4c5d6e7f",
        "created": "2026-12-01T08:00:00-05:00",
        "created_by": "system-fixtures",
        "occurred": None,
    },
    # Library
    {
        "event_id": "event-eee3da25-7c5f-5a46-bf5f-10f7deca73e2",
        "event_type": "completion",
        "event_pressure": "resolved",
        "name": "Library cared for",
        "description": (
            "The library was returned to order earlier in December."
        ),
        "household_id": "household-2af2-90d3-5efd-9c3e-1f2b4c5d6e7f",
        "space_id": "space-3c03f1e1-a230-5805-96f3-761d261f050b",
        "subject_id": "activity-20f562af-c06f-524b-9c0f-b0c6d0e21656",
        "created": "2026-12-03T15:50:00-05:00",
        "created_by": "member-5o6p7q8r-9s0t-1u2v-3w4x-5y6z7a8b9c0d",
        "member_id": "member-5o6p7q8r-9s0t-1u2v-3w4x-5y6z7a8b9c0d",
        "occurred": "2026-12-03T15:45:00-05:00",
    },
    # Entrance Hall
    {
        "event_id": "event-c8e8ddeb-1759-5139-90a2-df05d6a51094",
        "event_type": "observation",
        "event_pressure": "ephemeral",
        "name": "Wet entrance after a storm",
        "description": (
            "An old transient observation, retained in history after its "
            "relevance has expired."
        ),
        "household_id": "household-2af2-90d3-5efd-9c3e-1f2b4c5d6e7f",
        "space_id": "space-c5b88838-2036-5c02-98aa-927b87201361",
        "created": "2026-12-22T08:05:00-05:00",
        "duration": "PT12H",
        "created_by": "member-5y6z7a8b-9c0d-1e2f-3g4h-5i6j7k8l9m0n",
        "occurred": "2026-12-22T08:00:00-05:00",
    },
    # Conservatory
    {
        "event_id": "event-26412c65-1dc8-5ca3-adc8-d34fa95f29d1",
        "event_type": "completion",
        "event_pressure": "resolved",
        "name": "Conservatory refreshed",
        "description": (
            "The conservatory and accessible surfaces were cared for."
        ),
        "household_id": "household-2af2-90d3-5efd-9c3e-1f2b4c5d6e7f",
        "space_id": "space-4777ecd5-bd31-59e8-b63a-32f44333bcd1",
        "subject_id": "activity-aab9e745-ae5f-5eaf-ae2d-af9c8c7e1290",
        "created": "2026-12-23T10:05:00-05:00",
        "created_by": "member-3m4n5o6p-7q8r-9s0t-1u2v-3w4x5y6z7a8b",
        "member_id": "member-3m4n5o6p-7q8r-9s0t-1u2v-3w4x5y6z7a8b",
        "occurred": "2026-12-23T10:00:00-05:00",
    },
    # Drawing Room
    {
        "event_id": "event-5c9f4a4a-d098-5f2c-8921-0249c49d0e6a",
        "event_type": "completion",
        "event_pressure": "resolved",
        "name": "Drawing and dining rooms refreshed",
        "description": (
            "The rooms were restored after the winter family dinner."
        ),
        "household_id": "household-2af2-90d3-5efd-9c3e-1f2b4c5d6e7f",
        "space_id": "space-c5c244c9-4f65-58db-a1a7-6fc79db511c2",
        "subject_id": "activity-f9f06f96-2111-5f77-8505-81fcdd3daf90",
        "occurrence_id": "occurrence-96b593ff-520d-5620-abf0-0d5f5f4b841e",
        "created": "2026-12-26T11:05:00-05:00",
        "created_by": "member-5y6z7a8b-9c0d-1e2f-3g4h-5i6j7k8l9m0n",
        "member_id": "member-5y6z7a8b-9c0d-1e2f-3g4h-5i6j7k8l9m0n",
        "occurred": "2026-12-26T11:00:00-05:00",
    },
    # Dining Room
    {
        "event_id": "event-333aa2e9-74c9-5f00-ac77-231398ced428",
        "event_type": "completion",
        "event_pressure": "resolved",
        "name": "Drawing and dining rooms refreshed",
        "description": (
            "The rooms were restored after the winter family dinner."
        ),
        "household_id": "household-2af2-90d3-5efd-9c3e-1f2b4c5d6e7f",
        "space_id": "space-e2e66c43-b7a7-574e-80fc-b73f70b8b509",
        "subject_id": "activity-f9f06f96-2111-5f77-8505-81fcdd3daf90",
        "occurrence_id": "occurrence-96b593ff-520d-5620-abf0-0d5f5f4b841e",
        "created": "2026-12-26T11:05:00-05:00",
        "created_by": "member-5y6z7a8b-9c0d-1e2f-3g4h-5i6j7k8l9m0n",
        "member_id": "member-5y6z7a8b-9c0d-1e2f-3g4h-5i6j7k8l9m0n",
        "occurred": "2026-12-26T11:00:00-05:00",
    },
    # Conservatory
    {
        "event_id": "event-d6b475e3-d170-5678-9629-770b85119b32",
        "event_type": "observation",
        "event_pressure": "pending",
        "name": "Conservatory window cracked",
        "description": (
            "A mark on the conservatory glass was mistakenly reported as a "
            "crack."
        ),
        "household_id": "household-2af2-90d3-5efd-9c3e-1f2b4c5d6e7f",
        "space_id": "space-4777ecd5-bd31-59e8-b63a-32f44333bcd1",
        "created": "2026-12-29T14:05:00-05:00",
        "created_by": "member-1u2v3w4x-5y6z-7a8b-9c0d-1e2f3g4h5i6j",
        "occurred": "2026-12-29T14:00:00-05:00",
    },
    # Conservatory
    {
        "event_id": "event-c1084951-b580-50f0-b19f-5f77c654cf98",
        "event_type": "correction",
        "event_pressure": "resolved",
        "name": "Corrected conservatory window report",
        "description": (
            "No crack was found. Invalidate the original report without "
            "representing the correction as a completed repair."
        ),
        "household_id": "household-2af2-90d3-5efd-9c3e-1f2b4c5d6e7f",
        "space_id": "space-4777ecd5-bd31-59e8-b63a-32f44333bcd1",
        "linked_event_id": "event-d6b475e3-d170-5678-9629-770b85119b32",
        "created": "2026-12-30T09:05:00-05:00",
        "created_by": "member-3m4n5o6p-7q8r-9s0t-1u2v-3w4x5y6z7a8b",
        "occurred": "2026-12-30T09:00:00-05:00",
    },
    # Conservatory
    {
        "event_id": "event-e1f381ce-7a4e-5c66-a5c8-f40898c4888d",
        "event_type": "observation",
        "event_pressure": "ephemeral",
        "name": "Condensation on conservatory glass",
        "description": (
            "The corrected observation: the glass was temporarily misted, "
            "rather than damaged."
        ),
        "household_id": "household-2af2-90d3-5efd-9c3e-1f2b4c5d6e7f",
        "space_id": "space-4777ecd5-bd31-59e8-b63a-32f44333bcd1",
        "created": "2026-12-30T09:10:00-05:00",
        "duration": "P3D",
        "created_by": "member-3m4n5o6p-7q8r-9s0t-1u2v-3w4x5y6z7a8b",
        "occurred": "2026-12-29T14:00:00-05:00",
    },
    # Library
    {
        "event_id": "event-469bc4cd-5050-557b-b17f-d71c52f208cc",
        "event_type": "observation",
        "event_pressure": "opportunity",
        "name": "Library collection could be reorganised",
        "description": (
            "The books could be made easier to find, without any urgent "
            "requirement to do so."
        ),
        "household_id": "household-2af2-90d3-5efd-9c3e-1f2b4c5d6e7f",
        "space_id": "space-3c03f1e1-a230-5805-96f3-761d261f050b",
        "subject_id": "activity-27571aab-cabf-532d-b103-a7b2b8867e18",
        "created": "2026-12-30T14:05:00-05:00",
        "created_by": "member-5o6p7q8r-9s0t-1u2v-3w4x-5y6z7a8b9c0d",
        "occurred": "2026-12-30T14:00:00-05:00",
    },
    # Entrance Hall
    {
        "event_id": "event-b67cc345-3d7e-5e09-9cd1-bf22a3b57927",
        "event_type": "completion",
        "event_pressure": "resolved",
        "name": "Entrance and staircase reset",
        "description": (
            "Preparations for the evening gathering were completed."
        ),
        "household_id": "household-2af2-90d3-5efd-9c3e-1f2b4c5d6e7f",
        "space_id": "space-c5b88838-2036-5c02-98aa-927b87201361",
        "subject_id": "activity-7e1f5d21-16db-51e1-b71d-7dd4846f22f6",
        "occurrence_id": "occurrence-f47bf9d7-2ad9-50b2-b8c8-b94fbafd6a2c",
        "created": "2026-12-31T15:05:00-05:00",
        "created_by": "member-5y6z7a8b-9c0d-1e2f-3g4h-5i6j7k8l9m0n",
        "member_id": "member-5y6z7a8b-9c0d-1e2f-3g4h-5i6j7k8l9m0n",
        "occurred": "2026-12-31T15:00:00-05:00",
    },
    # Grand Staircase
    {
        "event_id": "event-0cb24ccf-0a34-5347-a366-be3db73c44ee",
        "event_type": "completion",
        "event_pressure": "resolved",
        "name": "Entrance and staircase reset",
        "description": (
            "Preparations for the evening gathering were completed."
        ),
        "household_id": "household-2af2-90d3-5efd-9c3e-1f2b4c5d6e7f",
        "space_id": "space-73cad891-f38b-5713-9849-376a70e88039",
        "subject_id": "activity-7e1f5d21-16db-51e1-b71d-7dd4846f22f6",
        "occurrence_id": "occurrence-f47bf9d7-2ad9-50b2-b8c8-b94fbafd6a2c",
        "created": "2026-12-31T15:05:00-05:00",
        "created_by": "member-5y6z7a8b-9c0d-1e2f-3g4h-5i6j7k8l9m0n",
        "member_id": "member-5y6z7a8b-9c0d-1e2f-3g4h-5i6j7k8l9m0n",
        "occurred": "2026-12-31T15:00:00-05:00",
    },
    # Grand Staircase
    {
        "event_id": "event-45222035-1f5d-5401-baa4-e0f259230632",
        "event_type": "observation",
        "event_pressure": "pending",
        "name": "Stair bannister needs attention",
        "description": (
            "A loose section was noticed after routine cleaning. Record the "
            "fault independently of the recent reset."
        ),
        "household_id": "household-2af2-90d3-5efd-9c3e-1f2b4c5d6e7f",
        "space_id": "space-73cad891-f38b-5713-9849-376a70e88039",
        "created": "2026-12-31T16:05:00-05:00",
        "created_by": "member-9c0d1e2f-3g4h-5i6j-7k8l-9m0n1o2p3q4r",
        "occurred": "2026-12-31T16:00:00-05:00",
    },
    {
        "event_id": "event-a140cbd9-0017-5714-bacf-f7a03a1f8f3c",
        "event_type": "calendar",
        "event_pressure": "ephemeral",
        "name": "Midnight gathering began",
        "description": (
            "The planned gathering commenced. Its time-bound context is "
            "derived from the linked calendar entry."
        ),
        "household_id": "household-2af2-90d3-5efd-9c3e-1f2b4c5d6e7f",
        "subject_id": "calendar-5f7b0fa7-6394-5c5d-942f-5e0a50e8dfd0",
        "created": "2026-12-31T20:05:00-05:00",
        "created_by": "member-5o6p7q8r-9s0t-1u2v-3w4x-5y6z7a8b9c0d",
        "occurred": "2026-12-31T20:00:00-05:00",
    },
    # The Potts
    # Invention Workshop
    {
        "event_id": "event-080007c3-423a-5e98-b2f8-273163a341fb",
        "event_type": "completion",
        "event_pressure": "resolved",
        "name": "Invention workshop restored",
        "description": (
            "The last full workshop reset, now outside its preferred and "
            "outer maintenance intervals."
        ),
        "household_id": "household-3b4c5d6e-7f8g-9h0i-1j2k-3l4m5n6o7p8q",
        "space_id": "space-93d11f79-159e-57f7-bb3b-542e13b212b9",
        "subject_id": "activity-ecb89241-a2ed-57d9-b8a4-2a4d75f873ea",
        "created": "2026-12-19T16:05:00+00:00",
        "created_by": "member-3g4h5i6j-7k8l-9m0n-1o2p-3q4r5s6t7u8v",
        "member_id": "member-3g4h5i6j-7k8l-9m0n-1o2p-3q4r5s6t7u8v",
        "occurred": "2026-12-19T16:00:00+00:00",
    },
    # Parts Store
    {
        "event_id": "event-999bd329-2a45-5335-9a9d-59af1fe64e5d",
        "event_type": "activity",
        "event_pressure": "pending",
        "name": "Parts store reorganisation requested",
        "description": "A specific one-off reorganisation has been agreed.",
        "household_id": "household-3b4c5d6e-7f8g-9h0i-1j2k-3l4m5n6o7p8q",
        "space_id": "space-547548b6-9f54-539f-ac3e-ffca2913ee7d",
        "subject_id": "activity-ca6d032f-398d-5102-a848-bb87fa6b6bc9",
        "created": "2026-12-27T11:05:00+00:00",
        "created_by": "member-7k8l9m0n-1o2p-3q4r-5s6t-7u8v9w0x1y2z",
        "occurred": "2026-12-27T11:00:00+00:00",
    },
    # Parts Store
    {
        "event_id": "event-d0436f36-4aff-5a21-affb-c072968244c9",
        "event_type": "observation",
        "event_pressure": "pending",
        "name": "Damaged storage crate",
        "description": (
            "A damaged crate is no longer suitable for keeping components "
            "organised."
        ),
        "household_id": "household-3b4c5d6e-7f8g-9h0i-1j2k-3l4m5n6o7p8q",
        "space_id": "space-547548b6-9f54-539f-ac3e-ffca2913ee7d",
        "created": "2026-12-28T10:05:00+00:00",
        "created_by": "member-3g4h5i6j-7k8l-9m0n-1o2p-3q4r5s6t7u8v",
        "occurred": "2026-12-28T10:00:00+00:00",
    },
    # Garage
    {
        "event_id": "event-b681c538-b9a7-53e1-b8e2-8a7374c90319",
        "event_type": "completion",
        "event_pressure": "resolved",
        "name": "Garage restored to working order",
        "description": "Equipment was returned to accessible locations.",
        "household_id": "household-3b4c5d6e-7f8g-9h0i-1j2k-3l4m5n6o7p8q",
        "space_id": "space-554e9317-afd5-51e8-b50f-92b7e2f1e6af",
        "subject_id": "activity-dbe93e37-64c8-5033-877e-5c09497705ce",
        "created": "2026-12-29T12:05:00+00:00",
        "created_by": "member-3g4h5i6j-7k8l-9m0n-1o2p-3q4r5s6t7u8v",
        "member_id": "member-3g4h5i6j-7k8l-9m0n-1o2p-3q4r5s6t7u8v",
        "occurred": "2026-12-29T12:00:00+00:00",
    },
    # Parts Store
    {
        "event_id": "event-2b5a63e6-04d5-5a1a-8ff7-de2a096c04ef",
        "event_type": "completion",
        "event_pressure": "resolved",
        "name": "Damaged crate replaced",
        "description": "The unusable crate has been replaced.",
        "household_id": "household-3b4c5d6e-7f8g-9h0i-1j2k-3l4m5n6o7p8q",
        "space_id": "space-547548b6-9f54-539f-ac3e-ffca2913ee7d",
        "linked_event_id": "event-d0436f36-4aff-5a21-affb-c072968244c9",
        "created": "2026-12-30T10:05:00+00:00",
        "created_by": "member-3g4h5i6j-7k8l-9m0n-1o2p-3q4r5s6t7u8v",
        "member_id": "member-3g4h5i6j-7k8l-9m0n-1o2p-3q4r5s6t7u8v",
        "occurred": "2026-12-30T10:00:00+00:00",
    },
    # Parts Store
    {
        "event_id": "event-1aa7f451-c466-550e-8a89-d9cde0f98e7e",
        "event_type": "completion",
        "event_pressure": "resolved",
        "name": "Invention parts store reorganised",
        "description": (
            "The proposed storage arrangement is now in place across the "
            "two spaces."
        ),
        "household_id": "household-3b4c5d6e-7f8g-9h0i-1j2k-3l4m5n6o7p8q",
        "space_id": "space-547548b6-9f54-539f-ac3e-ffca2913ee7d",
        "subject_id": "activity-ca6d032f-398d-5102-a848-bb87fa6b6bc9",
        "linked_event_id": "event-999bd329-2a45-5335-9a9d-59af1fe64e5d",
        "occurrence_id": "occurrence-b14b406d-ec25-5f4e-be25-143a5cfb3a41",
        "created": "2026-12-30T13:05:00+00:00",
        "created_by": "member-7k8l9m0n-1o2p-3q4r-5s6t-7u8v9w0x1y2z",
        "member_id": "member-7k8l9m0n-1o2p-3q4r-5s6t-7u8v9w0x1y2z",
        "occurred": "2026-12-30T13:00:00+00:00",
    },
    # Invention Workshop
    {
        "event_id": "event-c518743e-920a-5e83-a2f7-79c1cf275a89",
        "event_type": "completion",
        "event_pressure": "resolved",
        "name": "Invention parts store reorganised",
        "description": (
            "The proposed storage arrangement is now in place across the "
            "two spaces."
        ),
        "household_id": "household-3b4c5d6e-7f8g-9h0i-1j2k-3l4m5n6o7p8q",
        "space_id": "space-93d11f79-159e-57f7-bb3b-542e13b212b9",
        "subject_id": "activity-ca6d032f-398d-5102-a848-bb87fa6b6bc9",
        "occurrence_id": "occurrence-b14b406d-ec25-5f4e-be25-143a5cfb3a41",
        "created": "2026-12-30T13:05:00+00:00",
        "created_by": "member-7k8l9m0n-1o2p-3q4r-5s6t-7u8v9w0x1y2z",
        "member_id": "member-7k8l9m0n-1o2p-3q4r-5s6t-7u8v9w0x1y2z",
        "occurred": "2026-12-30T13:00:00+00:00",
    },
    # Invention Workshop
    {
        "event_id": "event-b956ddbc-4a0c-5cb2-bb65-cd03e862f62a",
        "event_type": "activity",
        "event_pressure": "recurring",
        "name": "Workshop reset requested",
        "description": (
            "A member explicitly noted the need for another recurring "
            "workshop reset after recent work. This is not a "
            "scheduler-generated due event."
        ),
        "household_id": "household-3b4c5d6e-7f8g-9h0i-1j2k-3l4m5n6o7p8q",
        "space_id": "space-93d11f79-159e-57f7-bb3b-542e13b212b9",
        "subject_id": "activity-ecb89241-a2ed-57d9-b8a4-2a4d75f873ea",
        "created": "2026-12-31T14:05:00+00:00",
        "created_by": "member-3g4h5i6j-7k8l-9m0n-1o2p-3q4r5s6t7u8v",
        "occurred": "2026-12-31T14:00:00+00:00",
    },
    # Invention Workshop
    {
        "event_id": "event-db6ac068-c2fc-5261-b781-600d9aeb6a9e",
        "event_type": "observation",
        "event_pressure": "pending",
        "name": "Workbench drawer jammed",
        "description": (
            "A drawer cannot be opened normally and needs attention."
        ),
        "household_id": "household-3b4c5d6e-7f8g-9h0i-1j2k-3l4m5n6o7p8q",
        "space_id": "space-93d11f79-159e-57f7-bb3b-542e13b212b9",
        "created": "2026-12-31T15:05:00+00:00",
        "created_by": "member-3g4h5i6j-7k8l-9m0n-1o2p-3q4r5s6t7u8v",
        "occurred": "2026-12-31T15:00:00+00:00",
    },
    # Garage
    {
        "event_id": "event-c9cd40ed-f3eb-551c-90f7-53a9a03d0b1d",
        "event_type": "observation",
        "event_pressure": "opportunity",
        "name": "Additional garage shelving",
        "description": (
            "Additional shelves could improve accessibility, but the garage "
            "remains usable."
        ),
        "household_id": "household-3b4c5d6e-7f8g-9h0i-1j2k-3l4m5n6o7p8q",
        "space_id": "space-554e9317-afd5-51e8-b50f-92b7e2f1e6af",
        "created": "2026-12-31T16:05:00+00:00",
        "created_by": "member-7k8l9m0n-1o2p-3q4r-5s6t-7u8v9w0x1y2z",
        "occurred": "2026-12-31T16:00:00+00:00",
    },
    {
        "event_id": "event-a7ca72da-8e7f-54a8-a4df-830ecf7b3b91",
        "event_type": "calendar",
        "event_pressure": "ephemeral",
        "name": "Workshop demonstration anticipated",
        "description": (
            "The upcoming demonstration is recognised. Use the linked "
            "calendar entry for preparation and recovery windows."
        ),
        "household_id": "household-3b4c5d6e-7f8g-9h0i-1j2k-3l4m5n6o7p8q",
        "subject_id": "calendar-5219215f-1d15-5159-94d7-0ab659c2c246",
        "created": "2026-12-31T17:00:00+00:00",
        "created_by": "member-3g4h5i6j-7k8l-9m0n-1o2p-3q4r5s6t7u8v",
        "occurred": "2027-01-02T11:00:00+00:00",
    },
    # Kitchen
    {
        "event_id": "event-d66ee0b4-e183-5289-84a3-6b1edce6bc80",
        "event_type": "completion",
        "event_pressure": "resolved",
        "name": "Kitchen and dining room reset",
        "description": "The family meal areas are ready to use.",
        "household_id": "household-3b4c5d6e-7f8g-9h0i-1j2k-3l4m5n6o7p8q",
        "space_id": "space-dfa525a9-ca68-5797-ba66-2fab5ebd2380",
        "subject_id": "activity-462d1d07-8ccf-58c5-9ee1-37b2ee95dc94",
        "occurrence_id": "occurrence-d2207b3a-8360-5848-9dd1-a1c757fc6ebb",
        "created": "2026-12-31T20:05:00+00:00",
        "created_by": "member-7k8l9m0n-1o2p-3q4r-5s6t-7u8v9w0x1y2z",
        "member_id": "member-7k8l9m0n-1o2p-3q4r-5s6t-7u8v9w0x1y2z",
        "occurred": "2026-12-31T20:00:00+00:00",
    },
    # Dining Room
    {
        "event_id": "event-eabbc7d6-d984-53f1-981b-6ac451e7a711",
        "event_type": "completion",
        "event_pressure": "resolved",
        "name": "Kitchen and dining room reset",
        "description": "The family meal areas are ready to use.",
        "household_id": "household-3b4c5d6e-7f8g-9h0i-1j2k-3l4m5n6o7p8q",
        "space_id": "space-4670ca6a-bddf-56e1-8e25-b18aa2990671",
        "subject_id": "activity-462d1d07-8ccf-58c5-9ee1-37b2ee95dc94",
        "occurrence_id": "occurrence-d2207b3a-8360-5848-9dd1-a1c757fc6ebb",
        "created": "2026-12-31T20:05:00+00:00",
        "created_by": "member-7k8l9m0n-1o2p-3q4r-5s6t-7u8v9w0x1y2z",
        "member_id": "member-7k8l9m0n-1o2p-3q4r-5s6t-7u8v9w0x1y2z",
        "occurred": "2026-12-31T20:00:00+00:00",
    },
    {
        "event_id": "event-683db9aa-2ee4-508a-b479-eda09e204e7e",
        "event_type": "completion",
        "event_pressure": "resolved",
        "name": "Materials and repairs reviewed",
        "description": (
            "Supplies and outstanding work were reviewed; the exact time of "
            "completion was not recorded."
        ),
        "household_id": "household-3b4c5d6e-7f8g-9h0i-1j2k-3l4m5n6o7p8q",
        "subject_id": "activity-4621d7b2-b969-5144-b1eb-12547c5f06db",
        "created": "2027-01-01T09:00:00+00:00",
        "created_by": "member-3g4h5i6j-7k8l-9m0n-1o2p-3q4r5s6t7u8v",
        "member_id": "member-3g4h5i6j-7k8l-9m0n-1o2p-3q4r5s6t7u8v",
        "occurred": None,
    },
    # Bathhouse
    # Laundry
    {
        "event_id": "event-0d330d90-a6e6-51b5-a554-dfaf8d836f74",
        "event_type": "completion",
        "event_pressure": "resolved",
        "name": "Laundry and linen availability restored",
        "description": (
            "Clean linen was returned to storage before the New Year "
            "preparations."
        ),
        "household_id": "household-4c5d6e7f-8g9h-0i1j-2k3l-4m5n6o7p8q9r",
        "space_id": "space-18db6006-9d76-53c1-bffd-21f8b5b301f9",
        "subject_id": "activity-1d869e85-1acf-5286-b296-fc6d29e7001f",
        "occurrence_id": "occurrence-125d221c-6ec2-5d39-bdaa-add03c90536c",
        "created": "2026-12-29T08:05:00+09:00",
        "created_by": "member-7e8f9g0h-1i2j-3k4l-5m6n-7o8p9q0r1s2t",
        "member_id": "member-7e8f9g0h-1i2j-3k4l-5m6n-7o8p9q0r1s2t",
        "occurred": "2026-12-29T08:00:00+09:00",
    },
    # Linen Store
    {
        "event_id": "event-76a145a6-6742-5fd9-a1b7-fbc799d3bd98",
        "event_type": "completion",
        "event_pressure": "resolved",
        "name": "Laundry and linen availability restored",
        "description": (
            "Clean linen was returned to storage before the New Year "
            "preparations."
        ),
        "household_id": "household-4c5d6e7f-8g9h-0i1j-2k3l-4m5n6o7p8q9r",
        "space_id": "space-38c6ddb1-2dd7-5302-bf36-cd6220ad0e81",
        "subject_id": "activity-1d869e85-1acf-5286-b296-fc6d29e7001f",
        "occurrence_id": "occurrence-125d221c-6ec2-5d39-bdaa-add03c90536c",
        "created": "2026-12-29T08:05:00+09:00",
        "created_by": "member-7e8f9g0h-1i2j-3k4l-5m6n-7o8p9q0r1s2t",
        "member_id": "member-7e8f9g0h-1i2j-3k4l-5m6n-7o8p9q0r1s2t",
        "occurred": "2026-12-29T08:00:00+09:00",
    },
    # Guest Rooms
    {
        "event_id": "event-dfcb3be7-67c3-5310-be07-e58432491e7d",
        "event_type": "observation",
        "event_pressure": "pending",
        "name": "Guest room door latch loose",
        "description": "One room door is not closing normally.",
        "household_id": "household-4c5d6e7f-8g9h-0i1j-2k3l-4m5n6o7p8q9r",
        "space_id": "space-5c6fa4e0-3b6d-5778-b974-6e0a55136c61",
        "created": "2026-12-30T14:05:00+09:00",
        "created_by": "member-db613e72-e8c3-539a-a680-e7f5efc710b7",
        "occurred": "2026-12-30T14:00:00+09:00",
    },
    # Guest Rooms
    {
        "event_id": "event-620b7315-c5bb-575f-a95e-2054d785d5d7",
        "event_type": "completion",
        "event_pressure": "resolved",
        "name": "Guest room door latch repaired",
        "description": "The room door is usable again.",
        "household_id": "household-4c5d6e7f-8g9h-0i1j-2k3l-4m5n6o7p8q9r",
        "space_id": "space-5c6fa4e0-3b6d-5778-b974-6e0a55136c61",
        "linked_event_id": "event-dfcb3be7-67c3-5310-be07-e58432491e7d",
        "created": "2026-12-31T09:05:00+09:00",
        "created_by": "member-db613e72-e8c3-539a-a680-e7f5efc710b7",
        "member_id": "member-db613e72-e8c3-539a-a680-e7f5efc710b7",
        "occurred": "2026-12-31T09:00:00+09:00",
    },
    # Entrance Bridge
    {
        "event_id": "event-a93b8e0f-667a-5bbb-8c76-a8db94f38747",
        "event_type": "completion",
        "event_pressure": "resolved",
        "name": "Guest arrival areas reset",
        "description": (
            "The arrival route was prepared in one operation spanning three "
            "spaces."
        ),
        "household_id": "household-4c5d6e7f-8g9h-0i1j-2k3l-4m5n6o7p8q9r",
        "space_id": "space-d3e3354a-fcda-5215-b99e-76e5745d6e96",
        "subject_id": "activity-e3c598e4-98fa-50f2-b937-3a51e811f8a6",
        "occurrence_id": "occurrence-7110ccbe-27d1-5c14-bfd8-fa27f661d7bf",
        "created": "2026-12-31T16:05:00+09:00",
        "created_by": "member-db613e72-e8c3-539a-a680-e7f5efc710b7",
        "member_id": "member-db613e72-e8c3-539a-a680-e7f5efc710b7",
        "occurred": "2026-12-31T16:00:00+09:00",
    },
    # Reception
    {
        "event_id": "event-05f6ddde-3b0e-5a89-9b25-b072fe600136",
        "event_type": "completion",
        "event_pressure": "resolved",
        "name": "Guest arrival areas reset",
        "description": (
            "The arrival route was prepared in one operation spanning three "
            "spaces."
        ),
        "household_id": "household-4c5d6e7f-8g9h-0i1j-2k3l-4m5n6o7p8q9r",
        "space_id": "space-986599fb-fb84-5d8e-871e-653b1fec7348",
        "subject_id": "activity-e3c598e4-98fa-50f2-b937-3a51e811f8a6",
        "occurrence_id": "occurrence-7110ccbe-27d1-5c14-bfd8-fa27f661d7bf",
        "created": "2026-12-31T16:05:00+09:00",
        "created_by": "member-db613e72-e8c3-539a-a680-e7f5efc710b7",
        "member_id": "member-db613e72-e8c3-539a-a680-e7f5efc710b7",
        "occurred": "2026-12-31T16:00:00+09:00",
    },
    # Entrance Hall
    {
        "event_id": "event-70b44ef5-c6a6-5041-8aff-6d6d96b6e499",
        "event_type": "completion",
        "event_pressure": "resolved",
        "name": "Guest arrival areas reset",
        "description": (
            "The arrival route was prepared in one operation spanning three "
            "spaces."
        ),
        "household_id": "household-4c5d6e7f-8g9h-0i1j-2k3l-4m5n6o7p8q9r",
        "space_id": "space-84143204-ebc5-5655-8a8c-63242d31ae41",
        "subject_id": "activity-e3c598e4-98fa-50f2-b937-3a51e811f8a6",
        "occurrence_id": "occurrence-7110ccbe-27d1-5c14-bfd8-fa27f661d7bf",
        "created": "2026-12-31T16:05:00+09:00",
        "created_by": "member-db613e72-e8c3-539a-a680-e7f5efc710b7",
        "member_id": "member-db613e72-e8c3-539a-a680-e7f5efc710b7",
        "occurred": "2026-12-31T16:00:00+09:00",
    },
    {
        "event_id": "event-f5903b2c-96fb-5fa7-aa55-276f177f52e0",
        "event_type": "calendar",
        "event_pressure": "ephemeral",
        "name": "New Year bathing celebrations began",
        "description": (
            "The celebration began as planned. Its contextual influence is "
            "defined by the referenced calendar entry."
        ),
        "household_id": "household-4c5d6e7f-8g9h-0i1j-2k3l-4m5n6o7p8q9r",
        "subject_id": "calendar-23056c7b-75a3-52a7-abd3-0ba2f6f7d4fa",
        "created": "2026-12-31T18:05:00+09:00",
        "created_by": "member-19a30918-ad1f-5aa4-b969-27376214fde5",
        "occurred": "2026-12-31T18:00:00+09:00",
    },
    # Private Baths
    {
        "event_id": "event-6a418855-8468-5042-940a-7a77eedfe513",
        "event_type": "completion",
        "event_pressure": "resolved",
        "name": "Private baths and changing rooms refreshed",
        "description": (
            "The private facilities were brought back into service after "
            "the celebrations."
        ),
        "household_id": "household-4c5d6e7f-8g9h-0i1j-2k3l-4m5n6o7p8q9r",
        "space_id": "space-f1c84ca7-b60c-57f7-a94d-69a12b6d1ea1",
        "subject_id": "activity-fdc4bacc-14cb-5c1d-a594-964251ddc3b0",
        "occurrence_id": "occurrence-ed14cfd6-b30d-5beb-8d70-453f00ef6081",
        "created": "2027-01-01T11:35:00+09:00",
        "created_by": "member-7e8f9g0h-1i2j-3k4l-5m6n-7o8p9q0r1s2t",
        "member_id": "member-7e8f9g0h-1i2j-3k4l-5m6n-7o8p9q0r1s2t",
        "occurred": "2027-01-01T11:30:00+09:00",
    },
    # Changing Rooms
    {
        "event_id": "event-73c2986b-210b-5e4e-940e-85dab49568db",
        "event_type": "completion",
        "event_pressure": "resolved",
        "name": "Private baths and changing rooms refreshed",
        "description": (
            "The private facilities were brought back into service after "
            "the celebrations."
        ),
        "household_id": "household-4c5d6e7f-8g9h-0i1j-2k3l-4m5n6o7p8q9r",
        "space_id": "space-76b77cce-0205-5962-9fb5-ec0e7021cd43",
        "subject_id": "activity-fdc4bacc-14cb-5c1d-a594-964251ddc3b0",
        "occurrence_id": "occurrence-ed14cfd6-b30d-5beb-8d70-453f00ef6081",
        "created": "2027-01-01T11:35:00+09:00",
        "created_by": "member-7e8f9g0h-1i2j-3k4l-5m6n-7o8p9q0r1s2t",
        "member_id": "member-7e8f9g0h-1i2j-3k4l-5m6n-7o8p9q0r1s2t",
        "occurred": "2027-01-01T11:30:00+09:00",
    },
    # Main Bathing Hall
    {
        "event_id": "event-3a3d3ecf-ccf6-5a77-98ae-9a16edd9ec85",
        "event_type": "completion",
        "event_pressure": "resolved",
        "name": "Communal bathing hall prepared",
        "description": (
            "The shared bathing hall is ready for the next period of use."
        ),
        "household_id": "household-4c5d6e7f-8g9h-0i1j-2k3l-4m5n6o7p8q9r",
        "space_id": "space-14eb353b-4e7c-5997-8eed-188404a26dac",
        "subject_id": "activity-398dd784-b9a1-536f-ab06-64dda25a4298",
        "created": "2027-01-01T12:05:00+09:00",
        "created_by": "member-7e8f9g0h-1i2j-3k4l-5m6n-7o8p9q0r1s2t",
        "member_id": "member-7e8f9g0h-1i2j-3k4l-5m6n-7o8p9q0r1s2t",
        "occurred": "2027-01-01T12:00:00+09:00",
    },
    # Kitchen
    {
        "event_id": "event-2b987cef-5a72-5231-955b-37bf7d89ff47",
        "event_type": "completion",
        "event_pressure": "resolved",
        "name": "Kitchen and dining hall reset",
        "description": "Meal preparation and dining areas have been restored.",
        "household_id": "household-4c5d6e7f-8g9h-0i1j-2k3l-4m5n6o7p8q9r",
        "space_id": "space-30a0dd5a-c992-515e-a80e-f135c8a72b6d",
        "subject_id": "activity-0eb59930-4b00-5214-9245-02c47c5f9e41",
        "occurrence_id": "occurrence-d08f7f60-cb43-503d-8b92-dd5e3fa4c488",
        "created": "2027-01-01T13:05:00+09:00",
        "created_by": "member-db613e72-e8c3-539a-a680-e7f5efc710b7",
        "member_id": "member-db613e72-e8c3-539a-a680-e7f5efc710b7",
        "occurred": "2027-01-01T13:00:00+09:00",
    },
    # Dining Hall
    {
        "event_id": "event-a4a71e14-b6a8-5c01-9446-0aa2ffce9840",
        "event_type": "completion",
        "event_pressure": "resolved",
        "name": "Kitchen and dining hall reset",
        "description": "Meal preparation and dining areas have been restored.",
        "household_id": "household-4c5d6e7f-8g9h-0i1j-2k3l-4m5n6o7p8q9r",
        "space_id": "space-dbf46555-dca3-5527-a48d-d46611bacb6d",
        "subject_id": "activity-0eb59930-4b00-5214-9245-02c47c5f9e41",
        "occurrence_id": "occurrence-d08f7f60-cb43-503d-8b92-dd5e3fa4c488",
        "created": "2027-01-01T13:05:00+09:00",
        "created_by": "member-db613e72-e8c3-539a-a680-e7f5efc710b7",
        "member_id": "member-db613e72-e8c3-539a-a680-e7f5efc710b7",
        "occurred": "2027-01-01T13:00:00+09:00",
    },
    # Linen Store
    {
        "event_id": "event-f6cd1735-b4fd-516e-b0fb-fa8e92c95c8a",
        "event_type": "observation",
        "event_pressure": "pending",
        "name": "Clean linen running low",
        "description": (
            "The celebration has depleted the clean linen supply. The "
            "current condition needs attention."
        ),
        "household_id": "household-4c5d6e7f-8g9h-0i1j-2k3l-4m5n6o7p8q9r",
        "space_id": "space-38c6ddb1-2dd7-5302-bf36-cd6220ad0e81",
        "subject_id": "activity-1d869e85-1acf-5286-b296-fc6d29e7001f",
        "created": "2027-01-01T15:05:00+09:00",
        "created_by": "member-7e8f9g0h-1i2j-3k4l-5m6n-7o8p9q0r1s2t",
        "occurred": "2027-01-01T15:00:00+09:00",
    },
    # Private Baths
    {
        "event_id": "event-9c89c289-d49a-5e5f-9d69-71f177336ac9",
        "event_type": "calendar",
        "event_pressure": "ephemeral",
        "name": "Unexpected arrival of a demanding guest",
        "description": (
            "An unplanned guest arrival introduces a new transient pressure "
            "independently of the existing calendar."
        ),
        "household_id": "household-4c5d6e7f-8g9h-0i1j-2k3l-4m5n6o7p8q9r",
        "space_id": "space-f1c84ca7-b60c-57f7-a94d-69a12b6d1ea1",
        "occurrence_id": "occurrence-66385901-33ac-51ae-903d-ba883d1b94c7",
        "created": "2027-01-01T16:05:00+09:00",
        "duration": "PT12H",
        "created_by": "member-19a30918-ad1f-5aa4-b969-27376214fde5",
        "occurred": "2027-01-01T16:00:00+09:00",
    },
    # Changing Rooms
    {
        "event_id": "event-afe276a9-7027-5c49-a599-ab272ea36332",
        "event_type": "calendar",
        "event_pressure": "ephemeral",
        "name": "Unexpected arrival of a demanding guest",
        "description": (
            "An unplanned guest arrival introduces a new transient pressure "
            "independently of the existing calendar."
        ),
        "household_id": "household-4c5d6e7f-8g9h-0i1j-2k3l-4m5n6o7p8q9r",
        "space_id": "space-76b77cce-0205-5962-9fb5-ec0e7021cd43",
        "occurrence_id": "occurrence-66385901-33ac-51ae-903d-ba883d1b94c7",
        "created": "2027-01-01T16:05:00+09:00",
        "duration": "PT12H",
        "created_by": "member-19a30918-ad1f-5aa4-b969-27376214fde5",
        "occurred": "2027-01-01T16:00:00+09:00",
    },
    # Linen Store
    {
        "event_id": "event-5a4e5626-f305-5a56-b0fc-4f2b4ae5256f",
        "event_type": "observation",
        "event_pressure": "opportunity",
        "name": "Linen store could be reorganised",
        "description": (
            "A more accessible storage arrangement would be useful once the "
            "current stock pressure subsides."
        ),
        "household_id": "household-4c5d6e7f-8g9h-0i1j-2k3l-4m5n6o7p8q9r",
        "space_id": "space-38c6ddb1-2dd7-5302-bf36-cd6220ad0e81",
        "subject_id": "activity-c15d2e74-b547-5797-970b-ab34a7a4390a",
        "created": "2027-01-01T17:05:00+09:00",
        "created_by": "member-7e8f9g0h-1i2j-3k4l-5m6n-7o8p9q0r1s2t",
        "occurred": "2027-01-01T17:00:00+09:00",
    },
    {
        "event_id": "event-c28a256d-f28a-52b7-9cdd-ae07737cfffe",
        "event_type": "event",
        "event_pressure": "neutral",
        "name": "Evening shift handover recorded",
        "description": (
            "The handover was recorded for context without adding or "
            "relieving cleaning pressure."
        ),
        "household_id": "household-4c5d6e7f-8g9h-0i1j-2k3l-4m5n6o7p8q9r",
        "created": "2027-01-01T18:15:00+09:00",
        "created_by": "member-db613e72-e8c3-539a-a680-e7f5efc710b7",
        "occurred": None,
    },
]
