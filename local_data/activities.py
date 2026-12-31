"""Representative household activity fixtures."""

ACTIVITIES = [
    # The Healer Family
    {
        "activity_id": "activity-e4f28848-511b-560f-987c-2c397aa150b1",
        "household_id": "household-8a2d161e-e124-59d5-8a72-a812c10d1e83",
        "name": "Reset the kitchen and dining room",
        "description": (
            "Make the kitchen and dining area ready for everyday family meals."
        ),
        "guidance": (
            "Clear the surfaces, put things away and deal with food spills. "
            "Leave the areas usable rather than aiming for perfection."
        ),
        "space_ids": [
            "space-7g8h9i0j-1k2l-3m4n-5o6p-7q8r9s0t1u2v",  # Kitchen
            "space-0j1k2l3m-4n5o-6p7q-8r9s-0t1u2v3w4x5y",  # Dining Room
        ],
        "window": {
            "preferred": "P3D",
            "outer": "P7D",
        },
        "duration": "PT25M",
        "effort": "moderate",
    },
    {
        "activity_id": "activity-beabe3f3-2baa-562f-8307-d4c7d192cbd9",
        "household_id": "household-8a2d161e-e124-59d5-8a72-a812c10d1e83",
        "name": "Reset the family play spaces",
        "description": "Make room for the next round of play and family time.",
        "guidance": (
            "Return toys and books to their usual places; leave unfinished "
            "play that the children want to return to."
        ),
        "space_ids": [
            "space-1k2l3m4n-5o6p-7q8r-9s0t-1u2v3w4x5y6z",  # Playroom
            "space-8r9s0t1u-2v3w-4x5y-6z7a-8b9c0d1e2f3g",  # Sun Room
        ],
        "window": {
            "preferred": "P3D",
            "outer": "P7D",
        },
        "duration": "PT20M",
        "effort": "low",
    },
    {
        "activity_id": "activity-bb2fa043-699e-5725-89aa-e36476cd23f3",
        "household_id": "household-8a2d161e-e124-59d5-8a72-a812c10d1e83",
        "name": "Reset the family bedrooms",
        "description": "Keep the bedrooms comfortable and easy to use.",
        "guidance": (
            "Focus on clear floors, accessible belongings and fresh bedding "
            "as needed."
        ),
        "space_ids": [
            # Bandit and Chilli Bedroom
            "space-3c4d5e6f-7g8h-9i0j-1k2l-3m4n5o6p7q8r",
            # Bluey and Bingo's Bedroom
            "space-4d5e6f7g-8h9i-0j1k-2l3m-4n5o6p7q8r9s",
        ],
        "window": {
            "preferred": "P7D",
            "outer": "P10D",
        },
        "duration": "PT35M",
        "effort": "moderate",
    },
    {
        "activity_id": "activity-7a0351ac-8c7f-5b46-a20d-38ad71a2094b",
        "household_id": "household-8a2d161e-e124-59d5-8a72-a812c10d1e83",
        "name": "Refresh the bathrooms",
        "description": "Keep both bathrooms clean and ready for family use.",
        "guidance": (
            "Prioritise sinks, toilets and surfaces; tackle the more detailed "
            "cleaning when capacity allows."
        ),
        "space_ids": [
            "space-4n5o6p7q-8r9s-0t1u-2v3w-4x5y6z7a8b9c",  # Bathroom
            "space-5o6p7q8r-9s0t-1u2v-3w4x-5y6z7a8b9c0d",  # Half Bathroom
        ],
        "window": {
            "preferred": "P5D",
            "outer": "P8D",
        },
        "duration": "PT30M",
        "effort": "moderate",
    },
    {
        "activity_id": "activity-2c572922-f599-5f10-a8ca-1c186d5a7556",
        "household_id": "household-8a2d161e-e124-59d5-8a72-a812c10d1e83",
        "name": "Bring laundry back under control",
        "description": (
            "Keep the laundry moving and return clean linen to storage."
        ),
        "guidance": (
            "Include putting away clean laundry; avoid starting more loads "
            "than can be finished."
        ),
        "space_ids": [
            "space-7q8r9s0t-1u2v-3w4x-5y6z-7a8b9c0d1e2f",  # Laundry Room
            "space-6f7g8h9i-0j1k-2l3m-4n5o-6p7q8r9s0t1u",  # The Linen closet
        ],
        "window": {
            "preferred": "P5D",
            "outer": "P9D",
        },
        "duration": "PT45M",
        "effort": "low",
    },
    {
        "activity_id": "activity-80982ca7-0a19-53bc-92b5-09689b259a6e",
        "household_id": "household-8a2d161e-e124-59d5-8a72-a812c10d1e83",
        "name": "Reset entrances and circulation spaces",
        "description": "Keep the routes into and through the home clear.",
        "guidance": (
            "Return shoes and bags to their places and clear any dirt brought "
            "in from outside."
        ),
        "space_ids": [
            "space-0t1u2v3w-4x5y-6z7a-8b9c-0d1e2f3g4h5i",  # Foyer
            "space-9s0t1u2v-3w4x-5y6z-7a8b-9c0d1e2f3g4h",  # Front Porch
            "space-6p7q8r9s-0t1u-2v3w-4x5y-6z7a8b9c0d1e",  # Upstairs Hallway
        ],
        "window": {
            "preferred": "P7D",
            "outer": "P10D",
        },
        "duration": "PT20M",
        "effort": "low",
    },
    {
        "activity_id": "activity-ba2f2f66-08b9-5d0e-8368-3750be84376e",
        "household_id": "household-8a2d161e-e124-59d5-8a72-a812c10d1e83",
        "name": "Refresh the outdoor living areas",
        "description": "Make the outdoor sitting areas pleasant to use.",
        "guidance": (
            "Clear fallen leaves, wipe accessible furniture and return "
            "outdoor items to storage."
        ),
        "space_ids": [
            "space-8h9i0j1k-2l3m-4n5o-6p7q-8r9s0t1u2v3w",  # The Balcony
            "space-9i0j1k2l-3m4n-5o6p-7q8r-9s0t1u2v3w4x",  # The Verandah
        ],
        "window": {
            "preferred": "P14D",
            "outer": "P28D",
        },
        "duration": "PT30M",
        "effort": "moderate",
    },
    {
        "activity_id": "activity-31225027-8369-5ddd-8dde-6eb03960d844",
        "household_id": "household-8a2d161e-e124-59d5-8a72-a812c10d1e83",
        "name": "Keep the yards usable",
        "description": (
            "Keep outdoor spaces tidy, safe and inviting for family play."
        ),
        "guidance": (
            "Choose the seasonal work that will have the greatest impact on "
            "usability."
        ),
        "space_ids": [
            "space-1a2b3c4d-5e6f-7g8h-9i0j-1k2l3m4n5o6p",  # Backyard
            "space-2b3c4d5e-6f7g-8h9i-0j1k-2l3m4n5o6p7q",  # Frontyard
        ],
        "window": {
            "preferred": "P7D",
            "outer": "P14D",
        },
        "duration": "PT60M",
        "effort": "high",
    },
    {
        "activity_id": "activity-8a2be0f3-3d8e-5cf9-9410-a2be8fd2c3fd",
        "household_id": "household-8a2d161e-e124-59d5-8a72-a812c10d1e83",
        "name": "Keep the spare bedroom welcoming",
        "description": "Maintain a usable spare room for visitors.",
        "guidance": None,
        "space_ids": [
            "space-5e6f7g8h-9i0j-1k2l-3m4n-5o6p7q8r9s0t",  # Spare Bedroom
        ],
        "window": {
            "preferred": "P21D",
            "outer": "P35D",
        },
        "duration": "PT30M",
        "effort": "moderate",
    },
    {
        "activity_id": "activity-33acd346-d0a6-581e-bf0d-0bd112edfc31",
        "household_id": "household-8a2d161e-e124-59d5-8a72-a812c10d1e83",
        "name": "Restore order in the garage",
        "description": (
            "Keep stored belongings accessible and the usable floor area clear."
        ),
        "guidance": (
            "Group similar items together and make a small number of useful "
            "storage improvements."
        ),
        "space_ids": [
            "space-2l3m4n5o-6p7q-8r9s-0t1u-2v3w4x5y6z7a",  # Garage
        ],
        "window": {
            "preferred": "P28D",
            "outer": "P42D",
        },
        "duration": "PT90M",
        "effort": "high",
    },
    {
        "activity_id": "activity-b928c510-b6a7-5b55-9b45-a89ada31ae36",
        "household_id": "household-8a2d161e-e124-59d5-8a72-a812c10d1e83",
        "name": "Reset the study",
        "description": "Leave a clear workspace for the next person.",
        "guidance": None,
        "space_ids": [
            "space-3m4n5o6p-7q8r-9s0t-1u2v-3w4x5y6z7a8b",  # Study
        ],
        "window": {
            "preferred": "P14D",
            "outer": "P21D",
        },
        "duration": "PT15M",
        "effort": "low",
    },
    {
        "activity_id": "activity-e7dea898-f205-58b6-a73e-9ddaa1094fad",
        "household_id": "household-8a2d161e-e124-59d5-8a72-a812c10d1e83",
        "name": "Refresh the kitchen beyond the usual reset",
        "description": (
            "Address the less frequently cleaned parts of the kitchen."
        ),
        "guidance": (
            "Choose neglected surfaces, accessible appliance exteriors or "
            "cupboards according to condition."
        ),
        "space_ids": [
            "space-7g8h9i0j-1k2l-3m4n-5o6p-7q8r9s0t1u2v",  # Kitchen
        ],
        "window": {
            "preferred": "P28D",
            "outer": "P42D",
        },
        "duration": "PT90M",
        "effort": "high",
    },
    {
        "activity_id": "activity-b456faf2-3c4b-52f5-a5ec-b786347dde34",
        "household_id": "household-8a2d161e-e124-59d5-8a72-a812c10d1e83",
        "name": "Refresh bedding and household textiles",
        "description": (
            "Keep clean bedding and frequently used textiles available."
        ),
        "guidance": None,
        "space_ids": [
            # Bandit and Chilli Bedroom
            "space-3c4d5e6f-7g8h-9i0j-1k2l-3m4n5o6p7q8r",
            # Bluey and Bingo's Bedroom
            "space-4d5e6f7g-8h9i-0j1k-2l3m-4n5o6p7q8r9s",
            "space-6f7g8h9i-0j1k-2l3m-4n5o-6p7q8r9s0t1u",  # The Linen closet
        ],
        "window": {
            "preferred": "P7D",
            "outer": None,
        },
        "duration": "PT35M",
        "effort": "low",
    },
    {
        "activity_id": "activity-1c1fd8d9-1c75-58be-b384-082e23e10b32",
        "household_id": "household-8a2d161e-e124-59d5-8a72-a812c10d1e83",
        "name": "Review cleaning and household supplies",
        "description": (
            "Make sure the household has the supplies needed for regular care."
        ),
        "guidance": (
            "Check what is running low and make a short list of replacements."
        ),
        "space_ids": [],
        "window": {
            "preferred": "P28D",
            "outer": "P35D",
        },
        "duration": "PT15M",
        "effort": "low",
    },
    {
        "activity_id": "activity-6fb21a13-59bc-576d-8666-86e102f59e21",
        "household_id": "household-8a2d161e-e124-59d5-8a72-a812c10d1e83",
        "name": "Reorganise spare bedroom storage",
        "description": (
            "Make the spare room easier to use without requiring a regular "
            "maintenance cycle."
        ),
        "guidance": (
            "Agree what belongs in the room before moving items into other "
            "spaces."
        ),
        "space_ids": [
            "space-5e6f7g8h-9i0j-1k2l-3m4n-5o6p7q8r9s0t",  # Spare Bedroom
        ],
        "window": None,
        "duration": "PT75M",
        "effort": "high",
    },
    # The Addams Family
    {
        "activity_id": "activity-7e1f5d21-16db-51e1-b71d-7dd4846f22f6",
        "household_id": "household-2af2-90d3-5efd-9c3e-1f2b4c5d6e7f",
        "name": "Reset the entrance hall and staircase",
        "description": (
            "Keep the main routes through the mansion clear and presentable."
        ),
        "guidance": (
            "Give attention to heavily used areas and accessible bannisters."
        ),
        "space_ids": [
            "space-c5b88838-2036-5c02-98aa-927b87201361",  # Entrance Hall
            "space-73cad891-f38b-5713-9849-376a70e88039",  # Grand Staircase
        ],
        "window": {
            "preferred": "P7D",
            "outer": "P10D",
        },
        "duration": "PT30M",
        "effort": "moderate",
    },
    {
        "activity_id": "activity-f9f06f96-2111-5f77-8505-81fcdd3daf90",
        "household_id": "household-2af2-90d3-5efd-9c3e-1f2b4c5d6e7f",
        "name": "Refresh the drawing and dining rooms",
        "description": "Keep family gathering rooms ready for use.",
        "guidance": (
            "Prioritise clearing surfaces, dusting accessible furniture and "
            "restoring order after gatherings."
        ),
        "space_ids": [
            "space-c5c244c9-4f65-58db-a1a7-6fc79db511c2",  # Drawing Room
            "space-e2e66c43-b7a7-574e-80fc-b73f70b8b509",  # Dining Room
        ],
        "window": {
            "preferred": "P7D",
            "outer": "P14D",
        },
        "duration": "PT45M",
        "effort": "moderate",
    },
    {
        "activity_id": "activity-3301fdc6-1324-5c47-8d6e-c22c6b7c42fb",
        "household_id": "household-2af2-90d3-5efd-9c3e-1f2b4c5d6e7f",
        "name": "Reset the kitchen",
        "description": "Maintain a usable kitchen for family meals.",
        "guidance": None,
        "space_ids": [
            "space-80c35d71-a5e8-51e4-b222-facdfa1587bc",  # Kitchen
        ],
        "window": {
            "preferred": "P3D",
            "outer": "P7D",
        },
        "duration": "PT25M",
        "effort": "moderate",
    },
    {
        "activity_id": "activity-840ec6f8-165b-56bb-816c-b36213af2a56",
        "household_id": "household-2af2-90d3-5efd-9c3e-1f2b4c5d6e7f",
        "name": "Reset the children's bedrooms",
        "description": (
            "Keep personal spaces comfortable while respecting their "
            "occupants' belongings."
        ),
        "guidance": None,
        "space_ids": [
            "space-7009b378-ed51-5ba7-aa32-d01457244210",  # Wednesday's Bedroom
            "space-e0813712-bf38-5139-93cd-bce2a92226ed",  # Pugsley's Bedroom
        ],
        "window": {
            "preferred": "P7D",
            "outer": "P14D",
        },
        "duration": "PT30M",
        "effort": "moderate",
    },
    {
        "activity_id": "activity-6c0a9960-6317-51bc-babe-d841c78ede04",
        "household_id": "household-2af2-90d3-5efd-9c3e-1f2b4c5d6e7f",
        "name": "Refresh the family bedrooms",
        "description": (
            "Keep bedrooms comfortable and maintain usable surfaces."
        ),
        "guidance": None,
        "space_ids": [
            # Gomez and Morticia's Bedroom
            "space-fdaa0447-b364-566f-877d-d34d22f48a71",
            "space-4d5a0d4c-6f0d-56c1-bc3a-9ebf02cf2235",  # Grandmama's Bedroom
            # Uncle Fester's Bedroom
            "space-4730a0c7-39c0-525b-9fd5-d2917550666f",
        ],
        "window": {
            "preferred": "P7D",
            "outer": "P14D",
        },
        "duration": "PT50M",
        "effort": "moderate",
    },
    {
        "activity_id": "activity-8b710bb7-3231-54f0-ad3b-779624d6a9fa",
        "household_id": "household-2af2-90d3-5efd-9c3e-1f2b4c5d6e7f",
        "name": "Refresh the bathroom",
        "description": "Keep the bathroom clean and ready for use.",
        "guidance": None,
        "space_ids": [
            "space-8b210457-c891-51b3-a94a-121d56993de3",  # Bathroom
        ],
        "window": {
            "preferred": "P5D",
            "outer": "P8D",
        },
        "duration": "PT25M",
        "effort": "moderate",
    },
    {
        "activity_id": "activity-20f562af-c06f-524b-9c0f-b0c6d0e21656",
        "household_id": "household-2af2-90d3-5efd-9c3e-1f2b4c5d6e7f",
        "name": "Care for the library",
        "description": "Keep books accessible and the library pleasant to use.",
        "guidance": (
            "Dust accessible shelving and return displaced books; avoid "
            "reorganising collections unnecessarily."
        ),
        "space_ids": [
            "space-3c03f1e1-a230-5805-96f3-761d261f050b",  # Library
        ],
        "window": {
            "preferred": "P14D",
            "outer": "P28D",
        },
        "duration": "PT45M",
        "effort": "low",
    },
    {
        "activity_id": "activity-aab9e745-ae5f-5eaf-ae2d-af9c8c7e1290",
        "household_id": "household-2af2-90d3-5efd-9c3e-1f2b4c5d6e7f",
        "name": "Refresh the conservatory",
        "description": "Keep the conservatory tidy and the plants cared for.",
        "guidance": (
            "Remove dead leaves and inspect the condition of plants and "
            "accessible surfaces."
        ),
        "space_ids": [
            "space-4777ecd5-bd31-59e8-b63a-32f44333bcd1",  # Conservatory
        ],
        "window": {
            "preferred": "P7D",
            "outer": "P14D",
        },
        "duration": "PT40M",
        "effort": "moderate",
    },
    {
        "activity_id": "activity-d8147a27-1ee6-5103-a7bb-bb030ffcf732",
        "household_id": "household-2af2-90d3-5efd-9c3e-1f2b4c5d6e7f",
        "name": "Review attic and cellar storage",
        "description": (
            "Keep stored belongings accessible and identify anything needing "
            "attention."
        ),
        "guidance": (
            "Focus on one manageable collection or storage area at a time."
        ),
        "space_ids": [
            "space-56536bc8-c84d-5160-9254-8db3a27f6676",  # Attic
            "space-8c893e21-47b7-5097-a9f7-a844c40307a3",  # Cellar
        ],
        "window": {
            "preferred": "P28D",
            "outer": "P56D",
        },
        "duration": "PT120M",
        "effort": "high",
    },
    {
        "activity_id": "activity-562e062b-5406-5a6f-aaa8-65955237d2e9",
        "household_id": "household-2af2-90d3-5efd-9c3e-1f2b4c5d6e7f",
        "name": "Care for the gardens",
        "description": (
            "Keep the grounds usable and respond to seasonal growth."
        ),
        "guidance": None,
        "space_ids": [
            "space-e0fb76cf-43c0-5c50-ba88-953253c24876",  # Gardens
        ],
        "window": {
            "preferred": "P14D",
            "outer": "P28D",
        },
        "duration": "PT90M",
        "effort": "high",
    },
    {
        "activity_id": "activity-c4561722-6227-5673-98a7-659a873d3554",
        "household_id": "household-2af2-90d3-5efd-9c3e-1f2b4c5d6e7f",
        "name": "Inspect the family crypt and graveyard",
        "description": (
            "Keep paths and accessible areas clear and identify maintenance "
            "needs."
        ),
        "guidance": (
            "Limit work to safe, accessible surfaces and report anything "
            "needing specialist attention."
        ),
        "space_ids": [
            "space-2a56eaec-fede-5050-90d8-730ca842c138",  # Family Crypt
            "space-54f7826f-cafb-521d-8557-d700eb3c8eba",  # Family Graveyard
        ],
        "window": {
            "preferred": "P28D",
            "outer": "P56D",
        },
        "duration": "PT60M",
        "effort": "moderate",
    },
    {
        "activity_id": "activity-ceb1bb62-0b3d-535e-aa83-fc53c215c1ee",
        "household_id": "household-2af2-90d3-5efd-9c3e-1f2b4c5d6e7f",
        "name": "Refresh household textiles",
        "description": "Keep frequently used textiles fresh and usable.",
        "guidance": None,
        "space_ids": [
            "space-c5c244c9-4f65-58db-a1a7-6fc79db511c2",  # Drawing Room
            "space-e2e66c43-b7a7-574e-80fc-b73f70b8b509",  # Dining Room
        ],
        "window": {
            "preferred": "P28D",
            "outer": "P42D",
        },
        "duration": "PT50M",
        "effort": "low",
    },
    {
        "activity_id": "activity-a54850a9-c290-5ec7-b0b7-c59caeb2ec97",
        "household_id": "household-2af2-90d3-5efd-9c3e-1f2b4c5d6e7f",
        "name": "Review household maintenance supplies",
        "description": (
            "Check that materials for routine household care are available."
        ),
        "guidance": None,
        "space_ids": [],
        "window": {
            "preferred": "P28D",
            "outer": None,
        },
        "duration": "PT15M",
        "effort": "low",
    },
    {
        "activity_id": "activity-27571aab-cabf-532d-b103-a7b2b8867e18",
        "household_id": "household-2af2-90d3-5efd-9c3e-1f2b4c5d6e7f",
        "name": "Reorganise the library collection",
        "description": (
            "Improve access to frequently used books and reduce accumulated "
            "clutter."
        ),
        "guidance": (
            "Agree how the collection should be organised before moving a "
            "substantial number of books."
        ),
        "space_ids": [
            "space-3c03f1e1-a230-5805-96f3-761d261f050b",  # Library
        ],
        "window": None,
        "duration": "PT120M",
        "effort": "high",
    },
    # The Potts
    {
        "activity_id": "activity-462d1d07-8ccf-58c5-9ee1-37b2ee95dc94",
        "household_id": "household-3b4c5d6e-7f8g-9h0i-1j2k-3l4m5n6o7p8q",
        "name": "Reset the kitchen and dining room",
        "description": "Maintain space for family meals and food preparation.",
        "guidance": None,
        "space_ids": [
            "space-dfa525a9-ca68-5797-ba66-2fab5ebd2380",  # Kitchen
            "space-4670ca6a-bddf-56e1-8e25-b18aa2990671",  # Dining Room
        ],
        "window": {
            "preferred": "P3D",
            "outer": "P7D",
        },
        "duration": "PT25M",
        "effort": "moderate",
    },
    {
        "activity_id": "activity-37fdedf2-c253-5a6d-8fea-c07cd19681b0",
        "household_id": "household-3b4c5d6e-7f8g-9h0i-1j2k-3l4m5n6o7p8q",
        "name": "Review the pantry",
        "description": "Keep provisions visible and easy to use.",
        "guidance": (
            "Identify items approaching their use-by date and note anything "
            "that needs replenishing."
        ),
        "space_ids": [
            "space-61f43ad5-47ec-5ccc-a8e1-352d57127b06",  # Pantry
        ],
        "window": {
            "preferred": "P14D",
            "outer": "P28D",
        },
        "duration": "PT20M",
        "effort": "low",
    },
    {
        "activity_id": "activity-aaf3bd29-553f-55ca-bea2-920853afc26f",
        "household_id": "household-3b4c5d6e-7f8g-9h0i-1j2k-3l4m5n6o7p8q",
        "name": "Refresh the sitting room and entrance",
        "description": "Keep the family's shared living space welcoming.",
        "guidance": None,
        "space_ids": [
            "space-174ce1a3-5fd9-53f8-9e6f-be4655556a1f",  # Sitting Room
            "space-a2f33102-2b72-5a0b-b447-04e29a27884f",  # Entrance Hall
        ],
        "window": {
            "preferred": "P7D",
            "outer": "P10D",
        },
        "duration": "PT25M",
        "effort": "low",
    },
    {
        "activity_id": "activity-d0020cec-8762-5a0b-a4d7-975621afeebe",
        "household_id": "household-3b4c5d6e-7f8g-9h0i-1j2k-3l4m5n6o7p8q",
        "name": "Reset the family bedrooms",
        "description": (
            "Maintain comfortable bedrooms and accessible personal belongings."
        ),
        "guidance": None,
        "space_ids": [
            # Caractacus's Bedroom
            "space-063299a8-877e-520f-995d-b81803916125",
            # Jeremy and Jemima's Bedroom
            "space-972880c4-2f6a-5984-953d-0b24a218f7c5",
            "space-9b19e1fc-2a98-5656-9523-080acb520987",  # Grandpa's Room
        ],
        "window": {
            "preferred": "P7D",
            "outer": "P14D",
        },
        "duration": "PT40M",
        "effort": "moderate",
    },
    {
        "activity_id": "activity-e8383d58-140d-59bf-b962-c76df16ad9aa",
        "household_id": "household-3b4c5d6e-7f8g-9h0i-1j2k-3l4m5n6o7p8q",
        "name": "Refresh the bathroom",
        "description": "Keep the bathroom ready for daily family use.",
        "guidance": None,
        "space_ids": [
            "space-fa0e7b0f-6c56-5cb2-aad0-7a36952c9414",  # Bathroom
        ],
        "window": {
            "preferred": "P5D",
            "outer": "P8D",
        },
        "duration": "PT20M",
        "effort": "moderate",
    },
    {
        "activity_id": "activity-ecb89241-a2ed-57d9-b8a4-2a4d75f873ea",
        "household_id": "household-3b4c5d6e-7f8g-9h0i-1j2k-3l4m5n6o7p8q",
        "name": "Restore the invention workshop",
        "description": "Make the workshop usable for the next invention.",
        "guidance": (
            "Clear a working area, return tools and separate useful materials "
            "from items requiring a decision."
        ),
        "space_ids": [
            "space-93d11f79-159e-57f7-bb3b-542e13b212b9",  # Invention Workshop
        ],
        "window": {
            "preferred": "P7D",
            "outer": "P10D",
        },
        "duration": "PT60M",
        "effort": "high",
    },
    {
        "activity_id": "activity-dbe93e37-64c8-5033-877e-5c09497705ce",
        "household_id": "household-3b4c5d6e-7f8g-9h0i-1j2k-3l4m5n6o7p8q",
        "name": "Keep the garage in working order",
        "description": "Keep equipment accessible and the vehicle area clear.",
        "guidance": (
            "Tidy stored items and record equipment faults rather than "
            "attempting unfamiliar repairs."
        ),
        "space_ids": [
            "space-554e9317-afd5-51e8-b50f-92b7e2f1e6af",  # Garage
        ],
        "window": {
            "preferred": "P14D",
            "outer": "P28D",
        },
        "duration": "PT45M",
        "effort": "moderate",
    },
    {
        "activity_id": "activity-71c36941-947b-5039-b752-06c4b8093222",
        "household_id": "household-3b4c5d6e-7f8g-9h0i-1j2k-3l4m5n6o7p8q",
        "name": "Maintain the parts store",
        "description": "Make components easy to locate when inventing.",
        "guidance": None,
        "space_ids": [
            "space-547548b6-9f54-539f-ac3e-ffca2913ee7d",  # Parts Store
        ],
        "window": {
            "preferred": "P21D",
            "outer": "P35D",
        },
        "duration": "PT60M",
        "effort": "moderate",
    },
    {
        "activity_id": "activity-b7757aa0-0bb6-5e43-af78-e72d02da6529",
        "household_id": "household-3b4c5d6e-7f8g-9h0i-1j2k-3l4m5n6o7p8q",
        "name": "Review the windmill's condition",
        "description": (
            "Identify any deterioration that could affect use of the property."
        ),
        "guidance": (
            "Carry out a visual check from safe, accessible locations and "
            "note anything requiring professional inspection."
        ),
        "space_ids": [
            "space-61d7dc20-a39d-5f2c-9cee-098a1249ff7f",  # Windmill
        ],
        "window": {
            "preferred": "P28D",
            "outer": "P56D",
        },
        "duration": "PT30M",
        "effort": "low",
    },
    {
        "activity_id": "activity-632c3fa6-1da8-5e91-b1a8-4b70033ed4d5",
        "household_id": "household-3b4c5d6e-7f8g-9h0i-1j2k-3l4m5n6o7p8q",
        "name": "Keep the garden and courtyard usable",
        "description": "Maintain outdoor areas for use by the family.",
        "guidance": None,
        "space_ids": [
            "space-9a1296fa-30b3-547a-bfa2-710984b9f44a",  # Garden
            "space-8915d3af-8829-5d94-b477-57678e7e5d18",  # Courtyard
        ],
        "window": {
            "preferred": "P7D",
            "outer": "P14D",
        },
        "duration": "PT60M",
        "effort": "high",
    },
    {
        "activity_id": "activity-b6f563e5-f72e-55e1-8792-90782abf443b",
        "household_id": "household-3b4c5d6e-7f8g-9h0i-1j2k-3l4m5n6o7p8q",
        "name": "Review the outbuildings",
        "description": (
            "Keep accessible storage organised and identify repairs."
        ),
        "guidance": None,
        "space_ids": [
            "space-e8fde3ae-520b-52e3-9666-58e977c316bc",  # Outbuildings
        ],
        "window": {
            "preferred": "P28D",
            "outer": "P42D",
        },
        "duration": "PT45M",
        "effort": "moderate",
    },
    {
        "activity_id": "activity-4621d7b2-b969-5144-b1eb-12547c5f06db",
        "household_id": "household-3b4c5d6e-7f8g-9h0i-1j2k-3l4m5n6o7p8q",
        "name": "Plan materials and household repairs",
        "description": (
            "Review supplies, outstanding repairs and upcoming work."
        ),
        "guidance": None,
        "space_ids": [],
        "window": {
            "preferred": "P14D",
            "outer": None,
        },
        "duration": "PT20M",
        "effort": "low",
    },
    {
        "activity_id": "activity-ca6d032f-398d-5102-a848-bb87fa6b6bc9",
        "household_id": "household-3b4c5d6e-7f8g-9h0i-1j2k-3l4m5n6o7p8q",
        "name": "Reorganise the invention parts store",
        "description": (
            "Create a more useful arrangement of tools and components."
        ),
        "guidance": (
            "Choose a workable storage system and complete one defined area "
            "before expanding the project."
        ),
        "space_ids": [
            "space-547548b6-9f54-539f-ac3e-ffca2913ee7d",  # Parts Store
            "space-93d11f79-159e-57f7-bb3b-542e13b212b9",  # Invention Workshop
        ],
        "window": None,
        "duration": "PT120M",
        "effort": "high",
    },
    {
        "activity_id": "activity-93d28db8-4ebd-5fc4-a6ee-8d405b218cda",
        "household_id": "household-3b4c5d6e-7f8g-9h0i-1j2k-3l4m5n6o7p8q",
        "name": "Refresh bedding and household linen",
        "description": "Keep frequently used household textiles fresh.",
        "guidance": None,
        "space_ids": [
            # Caractacus's Bedroom
            "space-063299a8-877e-520f-995d-b81803916125",
            # Jeremy and Jemima's Bedroom
            "space-972880c4-2f6a-5984-953d-0b24a218f7c5",
            "space-9b19e1fc-2a98-5656-9523-080acb520987",  # Grandpa's Room
        ],
        "window": {
            "preferred": "P7D",
            "outer": "P10D",
        },
        "duration": "PT30M",
        "effort": "low",
    },
    # Bathhouse
    {
        "activity_id": "activity-e3c598e4-98fa-50f2-b937-3a51e811f8a6",
        "household_id": "household-4c5d6e7f-8g9h-0i1j-2k3l-4m5n6o7p8q9r",
        "name": "Reset the guest arrival areas",
        "description": "Keep the arrival route tidy and welcoming for guests.",
        "guidance": None,
        "space_ids": [
            "space-d3e3354a-fcda-5215-b99e-76e5745d6e96",  # Entrance Bridge
            "space-986599fb-fb84-5d8e-871e-653b1fec7348",  # Reception
            "space-84143204-ebc5-5655-8a8c-63242d31ae41",  # Entrance Hall
        ],
        "window": {
            "preferred": "P1D",
            "outer": "P2D",
        },
        "duration": "PT25M",
        "effort": "moderate",
    },
    {
        "activity_id": "activity-398dd784-b9a1-536f-ab06-64dda25a4298",
        "household_id": "household-4c5d6e7f-8g9h-0i1j-2k3l-4m5n6o7p8q9r",
        "name": "Prepare the communal bathing hall",
        "description": (
            "Restore the shared bathing area between periods of use."
        ),
        "guidance": (
            "Follow the establishment's cleaning procedures and leave "
            "facilities ready for guests."
        ),
        "space_ids": [
            "space-14eb353b-4e7c-5997-8eed-188404a26dac",  # Main Bathing Hall
        ],
        "window": {
            "preferred": "P1D",
            "outer": "P2D",
        },
        "duration": "PT90M",
        "effort": "high",
    },
    {
        "activity_id": "activity-fdc4bacc-14cb-5c1d-a594-964251ddc3b0",
        "household_id": "household-4c5d6e7f-8g9h-0i1j-2k3l-4m5n6o7p8q9r",
        "name": "Refresh private baths and changing rooms",
        "description": (
            "Keep private bathing and changing facilities available and clean."
        ),
        "guidance": None,
        "space_ids": [
            "space-f1c84ca7-b60c-57f7-a94d-69a12b6d1ea1",  # Private Baths
            "space-76b77cce-0205-5962-9fb5-ec0e7021cd43",  # Changing Rooms
        ],
        "window": {
            "preferred": "P1D",
            "outer": "P2D",
        },
        "duration": "PT60M",
        "effort": "high",
    },
    {
        "activity_id": "activity-fb2a897f-0ce1-52a2-9c7b-ada1254a5974",
        "household_id": "household-4c5d6e7f-8g9h-0i1j-2k3l-4m5n6o7p8q9r",
        "name": "Prepare guest rooms",
        "description": "Make guest accommodation ready for the next arrival.",
        "guidance": None,
        "space_ids": [
            "space-5c6fa4e0-3b6d-5778-b974-6e0a55136c61",  # Guest Rooms
        ],
        "window": {
            "preferred": "P2D",
            "outer": "P3D",
        },
        "duration": "PT45M",
        "effort": "moderate",
    },
    {
        "activity_id": "activity-0eb59930-4b00-5214-9245-02c47c5f9e41",
        "household_id": "household-4c5d6e7f-8g9h-0i1j-2k3l-4m5n6o7p8q9r",
        "name": "Reset the kitchen and dining hall",
        "description": (
            "Return meal preparation and dining areas to a usable state."
        ),
        "guidance": None,
        "space_ids": [
            "space-30a0dd5a-c992-515e-a80e-f135c8a72b6d",  # Kitchen
            "space-dbf46555-dca3-5527-a48d-d46611bacb6d",  # Dining Hall
        ],
        "window": {
            "preferred": "P1D",
            "outer": "P2D",
        },
        "duration": "PT60M",
        "effort": "high",
    },
    {
        "activity_id": "activity-788ff7ac-6e00-5b27-afc3-fd377a6e45e4",
        "household_id": "household-4c5d6e7f-8g9h-0i1j-2k3l-4m5n6o7p8q9r",
        "name": "Review food storage",
        "description": (
            "Keep supplies organised and identify replenishment needs."
        ),
        "guidance": None,
        "space_ids": [
            "space-4d7a743b-d0e5-524f-918e-3e8d7e4ca771",  # Food Stores
        ],
        "window": {
            "preferred": "P7D",
            "outer": "P10D",
        },
        "duration": "PT25M",
        "effort": "low",
    },
    {
        "activity_id": "activity-1d869e85-1acf-5286-b296-fc6d29e7001f",
        "household_id": "household-4c5d6e7f-8g9h-0i1j-2k3l-4m5n6o7p8q9r",
        "name": "Maintain laundry and linen availability",
        "description": "Keep clean linen available where it is needed.",
        "guidance": None,
        "space_ids": [
            "space-18db6006-9d76-53c1-bffd-21f8b5b301f9",  # Laundry
            "space-38c6ddb1-2dd7-5302-bf36-cd6220ad0e81",  # Linen Store
        ],
        "window": {
            "preferred": "P2D",
            "outer": "P3D",
        },
        "duration": "PT60M",
        "effort": "moderate",
    },
    {
        "activity_id": "activity-4f8d288e-4dfe-59a3-923e-83726209d73f",
        "household_id": "household-4c5d6e7f-8g9h-0i1j-2k3l-4m5n6o7p8q9r",
        "name": "Reset the staff living areas",
        "description": "Keep staff spaces pleasant and usable.",
        "guidance": None,
        "space_ids": [
            # Staff Sleeping Quarters
            "space-b0d6787c-1f51-53b9-bba1-6640b81f477b",
            "space-61eeffd8-527b-5b89-9db7-11fa741bc3df",  # Staff Common Room
        ],
        "window": {
            "preferred": "P7D",
            "outer": "P10D",
        },
        "duration": "PT45M",
        "effort": "moderate",
    },
    {
        "activity_id": "activity-3debae18-cd88-5042-a1c6-c28fbc9ba4f5",
        "household_id": "household-4c5d6e7f-8g9h-0i1j-2k3l-4m5n6o7p8q9r",
        "name": "Review the boiler room",
        "description": (
            "Identify any notices or maintenance issues relating to equipment."
        ),
        "guidance": (
            "Perform only routine accessible checks and report equipment "
            "faults to a competent person."
        ),
        "space_ids": [
            "space-a452bf3f-3d79-57f4-92ea-d5400ab7f668",  # Boiler Room
        ],
        "window": {
            "preferred": "P7D",
            "outer": "P14D",
        },
        "duration": "PT20M",
        "effort": "low",
    },
    {
        "activity_id": "activity-09339b96-cd4d-5f70-90ba-819074059370",
        "household_id": "household-4c5d6e7f-8g9h-0i1j-2k3l-4m5n6o7p8q9r",
        "name": "Reset the manager's office",
        "description": "Maintain a clear workspace and accessible records.",
        "guidance": None,
        "space_ids": [
            "space-31d04067-e11c-57dc-9c7e-dbe91589c0be",  # Manager's Office
        ],
        "window": {
            "preferred": "P14D",
            "outer": "P21D",
        },
        "duration": "PT15M",
        "effort": "low",
    },
    {
        "activity_id": "activity-eef0a66d-eaee-55c7-927d-fb8a0f69de3e",
        "household_id": "household-4c5d6e7f-8g9h-0i1j-2k3l-4m5n6o7p8q9r",
        "name": "Refresh corridors and staircases",
        "description": "Keep circulation routes clear and presentable.",
        "guidance": None,
        "space_ids": [
            "space-3b5b46cf-7906-5a70-9fc8-16347c580db1",  # Corridors
            "space-698e91d4-c9d4-5ebf-ad76-a0d8cd66928b",  # Staircases
        ],
        "window": {
            "preferred": "P1D",
            "outer": "P3D",
        },
        "duration": "PT30M",
        "effort": "moderate",
    },
    {
        "activity_id": "activity-b2eaa96d-7471-5d98-9988-3e1552ab6957",
        "household_id": "household-4c5d6e7f-8g9h-0i1j-2k3l-4m5n6o7p8q9r",
        "name": "Reset the service yard",
        "description": (
            "Keep deliveries, waste handling and service access organised."
        ),
        "guidance": None,
        "space_ids": [
            "space-019672a0-ffec-579c-9a50-1a594782a9f7",  # Service Yard
        ],
        "window": {
            "preferred": "P7D",
            "outer": "P14D",
        },
        "duration": "PT40M",
        "effort": "moderate",
    },
    {
        "activity_id": "activity-e9fcf6d0-72bd-565b-83d9-dbdbe811d3d2",
        "household_id": "household-4c5d6e7f-8g9h-0i1j-2k3l-4m5n6o7p8q9r",
        "name": "Maintain the roof terrace",
        "description": (
            "Keep the accessible terrace area usable and identify maintenance "
            "needs."
        ),
        "guidance": None,
        "space_ids": [
            "space-cef90f2c-c261-5b64-a36c-5a2cef00fd4b",  # Roof Terrace
        ],
        "window": {
            "preferred": "P14D",
            "outer": "P28D",
        },
        "duration": "PT45M",
        "effort": "high",
    },
    {
        "activity_id": "activity-4a4b950c-85e7-58b1-8742-cd32ea3a8035",
        "household_id": "household-4c5d6e7f-8g9h-0i1j-2k3l-4m5n6o7p8q9r",
        "name": "Refresh less frequently cleaned guest areas",
        "description": (
            "Address accumulated maintenance beyond the usual resets."
        ),
        "guidance": (
            "Select priority areas according to their condition and the "
            "available staff capacity."
        ),
        "space_ids": [
            "space-986599fb-fb84-5d8e-871e-653b1fec7348",  # Reception
            "space-14eb353b-4e7c-5997-8eed-188404a26dac",  # Main Bathing Hall
            "space-f1c84ca7-b60c-57f7-a94d-69a12b6d1ea1",  # Private Baths
            "space-5c6fa4e0-3b6d-5778-b974-6e0a55136c61",  # Guest Rooms
        ],
        "window": {
            "preferred": "P28D",
            "outer": "P42D",
        },
        "duration": "PT120M",
        "effort": "high",
    },
    {
        "activity_id": "activity-6cbf7bc0-645b-5a33-b4d4-c4eebc9fcd36",
        "household_id": "household-4c5d6e7f-8g9h-0i1j-2k3l-4m5n6o7p8q9r",
        "name": "Review bathhouse care supplies",
        "description": "Check housekeeping supplies against expected demand.",
        "guidance": None,
        "space_ids": [],
        "window": {
            "preferred": "P7D",
            "outer": None,
        },
        "duration": "PT20M",
        "effort": "low",
    },
    {
        "activity_id": "activity-c15d2e74-b547-5797-970b-ab34a7a4390a",
        "household_id": "household-4c5d6e7f-8g9h-0i1j-2k3l-4m5n6o7p8q9r",
        "name": "Reorganise the linen store",
        "description": (
            "Improve access to linen and make stock easier to track."
        ),
        "guidance": "Agree sensible storage locations before moving stock.",
        "space_ids": [
            "space-38c6ddb1-2dd7-5302-bf36-cd6220ad0e81",  # Linen Store
        ],
        "window": None,
        "duration": "PT90M",
        "effort": "high",
    },
]
