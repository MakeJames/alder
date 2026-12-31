"""Representative household calendar fixtures."""

CALENDAR_ENTRIES = [
    # The Healer Family
    {
        "calendar_id": "calendar-578f39df-3d44-5d68-8bd7-ffc7cdaba816",
        "household_id": "household-8a2d161e-e124-59d5-8a72-a812c10d1e83",
        "name": "Christmas lunch",
        "description": "Family lunch followed by a relaxed afternoon outdoors.",
        "space_ids": [
            "space-7g8h9i0j-1k2l-3m4n-5o6p-7q8r9s0t1u2v",  # Kitchen
            "space-0j1k2l3m-4n5o-6p7q-8r9s-0t1u2v3w4x5y",  # Dining Room
            "space-9i0j1k2l-3m4n-5o6p-7q8r-9s0t1u2v3w4x",  # The Verandah
        ],
        "event_date": "2026-12-25",
        "event_time": "12:30:00",
        "created": "2026-12-01T09:00:00Z",
        "duration": "PT4H",
        "preparation_window": "P2D",
        "recovery_window": "P2D",
    },
    {
        "calendar_id": "calendar-9c95e6bf-661a-5276-a954-63e8b46ad278",
        "household_id": "household-8a2d161e-e124-59d5-8a72-a812c10d1e83",
        "name": "Friends staying overnight",
        "description": (
            "Prepare the spare room and shared facilities for visiting "
            "friends, then restore them after their departure."
        ),
        "space_ids": [
            "space-5e6f7g8h-9i0j-1k2l-3m4n-5o6p7q8r9s0t",  # Spare Bedroom
            "space-4n5o6p7q-8r9s-0t1u-2v3w-4x5y6z7a8b9c",  # Bathroom
            "space-6f7g8h9i-0j1k-2l3m-4n5o-6p7q8r9s0t1u",  # The Linen closet
            "space-7g8h9i0j-1k2l-3m4n-5o6p-7q8r9s0t1u2v",  # Kitchen
        ],
        "event_date": "2026-12-30",
        "event_time": "15:00:00",
        "created": "2026-12-01T09:00:00Z",
        "duration": "P1D",
        "preparation_window": "P3D",
        "recovery_window": "P2D",
    },
    {
        "calendar_id": "calendar-2e0fd0c7-1199-5265-9470-3ae7fb126efc",
        "household_id": "household-8a2d161e-e124-59d5-8a72-a812c10d1e83",
        "name": "New Year playdate",
        "description": "A few families are coming around for games and lunch.",
        "space_ids": [
            "space-1a2b3c4d-5e6f-7g8h-9i0j-1k2l3m4n5o6p",  # Backyard
            "space-1k2l3m4n-5o6p-7q8r-9s0t-1u2v3w4x5y6z",  # Playroom
            "space-7g8h9i0j-1k2l-3m4n-5o6p-7q8r9s0t1u2v",  # Kitchen
            "space-5o6p7q8r-9s0t-1u2v-3w4x-5y6z7a8b9c0d",  # Half Bathroom
        ],
        "event_date": "2027-01-02",
        "event_time": "10:00:00",
        "created": "2026-12-01T09:00:00Z",
        "duration": "PT4H",
        "preparation_window": "P1D",
        "recovery_window": "PT12H",
    },
    {
        "calendar_id": "calendar-1d65bd04-594f-5c44-bd92-e847a3a5b69e",
        "household_id": "household-8a2d161e-e124-59d5-8a72-a812c10d1e83",
        "name": "Family holiday visit",
        "description": (
            "Relatives will stay for several days; the arrival time is not "
            "yet confirmed."
        ),
        "space_ids": [
            "space-5e6f7g8h-9i0j-1k2l-3m4n-5o6p7q8r9s0t",  # Spare Bedroom
            "space-0j1k2l3m-4n5o-6p7q-8r9s-0t1u2v3w4x5y",  # Dining Room
            "space-6f7g8h9i-0j1k-2l3m-4n5o-6p7q8r9s0t1u",  # The Linen closet
        ],
        "event_date": "2027-01-08",
        "event_time": None,
        "created": "2026-12-01T09:00:00Z",
        "duration": "P3D",
        "preparation_window": "P3D",
        "recovery_window": "P1D",
    },
    {
        "calendar_id": "calendar-b88587c6-fce6-5a76-9cfa-cada933670ac",
        "household_id": "household-8a2d161e-e124-59d5-8a72-a812c10d1e83",
        "name": "Family day out",
        "description": "The family plans to spend the day away from home.",
        "space_ids": [],
        "event_date": "2027-01-12",
        "event_time": None,
        "created": "2026-12-01T09:00:00Z",
        "duration": "P1D",
        "preparation_window": None,
        "recovery_window": None,
    },
    # The Addams Family
    {
        "calendar_id": "calendar-259d730f-4224-501f-b24f-f86a6ef1897e",
        "household_id": "household-2af2-90d3-5efd-9c3e-1f2b4c5d6e7f",
        "name": "Winter family dinner",
        "description": (
            "An extended family dinner, with the usual preparations for guests."
        ),
        "space_ids": [
            "space-c5c244c9-4f65-58db-a1a7-6fc79db511c2",  # Drawing Room
            "space-e2e66c43-b7a7-574e-80fc-b73f70b8b509",  # Dining Room
            "space-80c35d71-a5e8-51e4-b222-facdfa1587bc",  # Kitchen
        ],
        "event_date": "2026-12-23",
        "event_time": "18:00:00",
        "created": "2026-12-01T09:00:00Z",
        "duration": "PT4H",
        "preparation_window": "P2D",
        "recovery_window": "P1D",
    },
    {
        "calendar_id": "calendar-5f7b0fa7-6394-5c5d-942f-5e0a50e8dfd0",
        "household_id": "household-2af2-90d3-5efd-9c3e-1f2b4c5d6e7f",
        "name": "Midnight gathering",
        "description": "An evening gathering that continues into the new year.",
        "space_ids": [
            "space-c5b88838-2036-5c02-98aa-927b87201361",  # Entrance Hall
            "space-73cad891-f38b-5713-9849-376a70e88039",  # Grand Staircase
            "space-c5c244c9-4f65-58db-a1a7-6fc79db511c2",  # Drawing Room
            "space-e2e66c43-b7a7-574e-80fc-b73f70b8b509",  # Dining Room
            "space-4777ecd5-bd31-59e8-b63a-32f44333bcd1",  # Conservatory
        ],
        "event_date": "2026-12-31",
        "event_time": "20:00:00",
        "created": "2026-12-01T09:00:00Z",
        "duration": "PT5H",
        "preparation_window": "P3D",
        "recovery_window": "P2D",
    },
    {
        "calendar_id": "calendar-c363c006-d155-599d-8892-f718acf2ccc5",
        "household_id": "household-2af2-90d3-5efd-9c3e-1f2b4c5d6e7f",
        "name": "Conservatory afternoon",
        "description": (
            "Friends are invited to see the family's unusual plant collection."
        ),
        "space_ids": [
            "space-4777ecd5-bd31-59e8-b63a-32f44333bcd1",  # Conservatory
            "space-c5c244c9-4f65-58db-a1a7-6fc79db511c2",  # Drawing Room
            "space-c5b88838-2036-5c02-98aa-927b87201361",  # Entrance Hall
        ],
        "event_date": "2027-01-02",
        "event_time": "14:00:00",
        "created": "2026-12-01T09:00:00Z",
        "duration": "PT3H",
        "preparation_window": "P2D",
        "recovery_window": "PT6H",
    },
    {
        "calendar_id": "calendar-a8425352-725b-57ee-8640-7acb07e70313",
        "household_id": "household-2af2-90d3-5efd-9c3e-1f2b4c5d6e7f",
        "name": "Library collection review",
        "description": (
            "A two-day review of books and stored collections, with no "
            "separate preparation window."
        ),
        "space_ids": [
            "space-3c03f1e1-a230-5805-96f3-761d261f050b",  # Library
            "space-56536bc8-c84d-5160-9254-8db3a27f6676",  # Attic
        ],
        "event_date": "2027-01-10",
        "event_time": None,
        "created": "2026-12-01T09:00:00Z",
        "duration": "P2D",
        "preparation_window": "PT0S",
        "recovery_window": None,
    },
    {
        "calendar_id": "calendar-fb65aec8-434f-55d1-8046-c27f77684b7b",
        "household_id": "household-2af2-90d3-5efd-9c3e-1f2b4c5d6e7f",
        "name": "Wednesday's weekend visit",
        "description": (
            "Wednesday is visiting for the weekend while living away from the "
            "household."
        ),
        "space_ids": [
            "space-7009b378-ed51-5ba7-aa32-d01457244210",  # Wednesday's Bedroom
            "space-8b210457-c891-51b3-a94a-121d56993de3",  # Bathroom
            "space-e2e66c43-b7a7-574e-80fc-b73f70b8b509",  # Dining Room
        ],
        "event_date": "2027-01-16",
        "event_time": "11:00:00",
        "created": "2026-12-01T09:00:00Z",
        "duration": "P2D",
        "preparation_window": "P2D",
        "recovery_window": "P1D",
    },
    # The Potts
    {
        "calendar_id": "calendar-83b7ed68-5911-54cc-be4b-950075fe062a",
        "household_id": "household-3b4c5d6e-7f8g-9h0i-1j2k-3l4m5n6o7p8q",
        "name": "Invention review afternoon",
        "description": (
            "The family spent the afternoon reviewing a collection of "
            "unfinished inventions."
        ),
        "space_ids": [
            "space-93d11f79-159e-57f7-bb3b-542e13b212b9",  # Invention Workshop
            "space-547548b6-9f54-539f-ac3e-ffca2913ee7d",  # Parts Store
            "space-554e9317-afd5-51e8-b50f-92b7e2f1e6af",  # Garage
        ],
        "event_date": "2026-12-29",
        "event_time": "13:00:00",
        "created": "2026-12-01T09:00:00Z",
        "duration": "PT5H",
        "preparation_window": "P1D",
        "recovery_window": "P3D",
    },
    {
        "calendar_id": "calendar-5219215f-1d15-5159-94d7-0ab659c2c246",
        "household_id": "household-3b4c5d6e-7f8g-9h0i-1j2k-3l4m5n6o7p8q",
        "name": "Workshop demonstration",
        "description": (
            "Friends are coming to see a new invention. The workshop and "
            "courtyard need to be accessible."
        ),
        "space_ids": [
            "space-93d11f79-159e-57f7-bb3b-542e13b212b9",  # Invention Workshop
            "space-554e9317-afd5-51e8-b50f-92b7e2f1e6af",  # Garage
            "space-8915d3af-8829-5d94-b477-57678e7e5d18",  # Courtyard
        ],
        "event_date": "2027-01-02",
        "event_time": "11:00:00",
        "created": "2026-12-01T09:00:00Z",
        "duration": "PT3H",
        "preparation_window": "P2D",
        "recovery_window": "P1D",
    },
    {
        "calendar_id": "calendar-5d9b8804-d349-51fb-9afd-d66da673868f",
        "household_id": "household-3b4c5d6e-7f8g-9h0i-1j2k-3l4m5n6o7p8q",
        "name": "Delivery of workshop materials",
        "description": (
            "A delivery of materials needs to be received and put away."
        ),
        "space_ids": [
            "space-547548b6-9f54-539f-ac3e-ffca2913ee7d",  # Parts Store
            "space-93d11f79-159e-57f7-bb3b-542e13b212b9",  # Invention Workshop
        ],
        "event_date": "2027-01-04",
        "event_time": "09:00:00",
        "created": "2026-12-01T09:00:00Z",
        "duration": "PT1H",
        "preparation_window": "PT0S",
        "recovery_window": "PT2H",
    },
    {
        "calendar_id": "calendar-94d5642e-4b06-5ee1-a097-55cf1e83f413",
        "household_id": "household-3b4c5d6e-7f8g-9h0i-1j2k-3l4m5n6o7p8q",
        "name": "Family picnic in the garden",
        "description": "A relaxed family lunch outdoors, weather permitting.",
        "space_ids": [
            "space-9a1296fa-30b3-547a-bfa2-710984b9f44a",  # Garden
            "space-8915d3af-8829-5d94-b477-57678e7e5d18",  # Courtyard
            "space-dfa525a9-ca68-5797-ba66-2fab5ebd2380",  # Kitchen
        ],
        "event_date": "2027-01-09",
        "event_time": "12:00:00",
        "created": "2026-12-01T09:00:00Z",
        "duration": "PT3H",
        "preparation_window": "P1D",
        "recovery_window": "PT6H",
    },
    {
        "calendar_id": "calendar-61fcde8f-33b4-5508-a825-3fa784040ab8",
        "household_id": "household-3b4c5d6e-7f8g-9h0i-1j2k-3l4m5n6o7p8q",
        "name": "Family excursion",
        "description": "The household is planning to be away for two days.",
        "space_ids": [],
        "event_date": "2027-01-15",
        "event_time": None,
        "created": "2026-12-01T09:00:00Z",
        "duration": "P2D",
        "preparation_window": None,
        "recovery_window": None,
    },
    # Bathhouse
    {
        "calendar_id": "calendar-9a974a64-c32a-5d5c-91bb-95c998a8cc32",
        "household_id": "household-4c5d6e7f-8g9h-0i1j-2k3l-4m5n6o7p8q9r",
        "name": "Winter guest booking",
        "description": "A small group of guests stayed for a winter visit.",
        "space_ids": [
            "space-5c6fa4e0-3b6d-5778-b974-6e0a55136c61",  # Guest Rooms
            "space-f1c84ca7-b60c-57f7-a94d-69a12b6d1ea1",  # Private Baths
            "space-38c6ddb1-2dd7-5302-bf36-cd6220ad0e81",  # Linen Store
            "space-18db6006-9d76-53c1-bffd-21f8b5b301f9",  # Laundry
        ],
        "event_date": "2026-12-26",
        "event_time": "15:00:00",
        "created": "2026-12-01T09:00:00Z",
        "duration": "P2D",
        "preparation_window": "P2D",
        "recovery_window": "P1D",
    },
    {
        "calendar_id": "calendar-23056c7b-75a3-52a7-abd3-0ba2f6f7d4fa",
        "household_id": "household-4c5d6e7f-8g9h-0i1j-2k3l-4m5n6o7p8q9r",
        "name": "New Year bathing celebrations",
        "description": (
            "An extended celebration with unusually high demand for the "
            "bathing and dining facilities."
        ),
        "space_ids": [
            "space-d3e3354a-fcda-5215-b99e-76e5745d6e96",  # Entrance Bridge
            "space-986599fb-fb84-5d8e-871e-653b1fec7348",  # Reception
            "space-14eb353b-4e7c-5997-8eed-188404a26dac",  # Main Bathing Hall
            "space-f1c84ca7-b60c-57f7-a94d-69a12b6d1ea1",  # Private Baths
            "space-76b77cce-0205-5962-9fb5-ec0e7021cd43",  # Changing Rooms
            "space-dbf46555-dca3-5527-a48d-d46611bacb6d",  # Dining Hall
            "space-30a0dd5a-c992-515e-a80e-f135c8a72b6d",  # Kitchen
        ],
        "event_date": "2026-12-31",
        "event_time": "18:00:00",
        "created": "2026-12-01T09:00:00Z",
        "duration": "PT16H",
        "preparation_window": "P3D",
        "recovery_window": "P2D",
    },
    {
        "calendar_id": "calendar-b829a4e0-1a23-5bac-8557-26bd3860cbfc",
        "household_id": "household-4c5d6e7f-8g9h-0i1j-2k3l-4m5n6o7p8q9r",
        "name": "Visiting river spirit",
        "description": (
            "A special guest has reserved bathing facilities. Allow time for "
            "preparation and for returning the facilities to normal "
            "afterwards."
        ),
        "space_ids": [
            "space-f1c84ca7-b60c-57f7-a94d-69a12b6d1ea1",  # Private Baths
            "space-76b77cce-0205-5962-9fb5-ec0e7021cd43",  # Changing Rooms
            "space-986599fb-fb84-5d8e-871e-653b1fec7348",  # Reception
            "space-18db6006-9d76-53c1-bffd-21f8b5b301f9",  # Laundry
        ],
        "event_date": "2027-01-02",
        "event_time": "14:00:00",
        "created": "2026-12-01T09:00:00Z",
        "duration": "PT6H",
        "preparation_window": "P1D",
        "recovery_window": "P1D",
    },
    {
        "calendar_id": "calendar-2a956798-fc74-5c1f-9477-6fe9bf4a33c3",
        "household_id": "household-4c5d6e7f-8g9h-0i1j-2k3l-4m5n6o7p8q9r",
        "name": "Scheduled boiler service",
        "description": (
            "A competent engineer is booked to service the equipment; keep "
            "access to the service areas clear."
        ),
        "space_ids": [
            "space-a452bf3f-3d79-57f4-92ea-d5400ab7f668",  # Boiler Room
            "space-019672a0-ffec-579c-9a50-1a594782a9f7",  # Service Yard
        ],
        "event_date": "2027-01-04",
        "event_time": "08:00:00",
        "created": "2026-12-01T09:00:00Z",
        "duration": "PT4H",
        "preparation_window": "P1D",
        "recovery_window": None,
    },
    {
        "calendar_id": "calendar-619b8cc9-e07c-5bca-b8bf-e90b1deed6d3",
        "household_id": "household-4c5d6e7f-8g9h-0i1j-2k3l-4m5n6o7p8q9r",
        "name": "Staff rest day",
        "description": (
            "A planned staff rest day. Avoid assuming the usual level of "
            "household work is available."
        ),
        "space_ids": [
            # Staff Sleeping Quarters
            "space-b0d6787c-1f51-53b9-bba1-6640b81f477b",
            "space-61eeffd8-527b-5b89-9db7-11fa741bc3df",  # Staff Common Room
        ],
        "event_date": "2027-01-08",
        "event_time": None,
        "created": "2026-12-01T09:00:00Z",
        "duration": "P1D",
        "preparation_window": None,
        "recovery_window": "PT0S",
    },
]
