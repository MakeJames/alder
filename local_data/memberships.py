"""Membership fixtures."""

MEMBERSHIPS = [
    # The Healer Family
    # Chilli
    {
        "membership_id": "membership-224b34e5-752f-4158-92f2-4e3e8557505b",
        "household_id": "household-8a2d161e-e124-59d5-8a72-a812c10d1e83",
        "member_id": "member-1a2b3c4d-5e6f-7g8h-9i0j-1k2l3m4n5o6p",
        "membership_event": "membership.joined",
        "event_date": "2018-10-01T10:25:12+10:00",
    },
    # Bandit
    {
        "membership_id": "membership-3e4f5g6h-7i8j-9k0l-1m2n-3o4p5q6r7s8t",
        "household_id": "household-8a2d161e-e124-59d5-8a72-a812c10d1e83",
        "member_id": "member-7g8h9i0j-1k2l-3m4n-5o6p-7q8r9s0t1u2v",
        "membership_event": "membership.joined",
        "event_date": "2018-10-01T10:27:45+10:00",
    },
    # The Addams Family
    # Morticia
    {
        "membership_id": "membership-5g6h7i8j-9k0l-1m2n-3o4p-5q6r7s8t9u0v",
        "household_id": "household-2af2-90d3-5efd-9c3e-1f2b4c5d6e7f",
        "member_id": "member-3m4n5o6p-7q8r-9s0t-1u2v-3w4x5y6z7a8b",
        "membership_event": "membership.joined",
        "event_date": "2023-05-20T16:30:13-04:00",
    },
    # Gomez
    {
        "membership_id": "membership-7h8i9j0k-1l2m-3n4o-5p6q-7r8s9t0u1v2w",
        "household_id": "household-2af2-90d3-5efd-9c3e-1f2b4c5d6e7f",
        "member_id": "member-5o6p7q8r-9s0t-1u2v-3w4x-5y6z7a8b9c0d",
        "membership_event": "membership.joined",
        "event_date": "2023-05-20T16:32:56-04:00",
    },
    # Wednesday
    {
        "membership_id": "membership-9i0j1k2l-3m4n-5o6p-7q8r-9s0t1u2v3w4x",
        "household_id": "household-2af2-90d3-5efd-9c3e-1f2b4c5d6e7f",
        "member_id": "member-9s0t1u2v-3w4x-5y6z-7a8b-9c0d1e2f3g4h",
        "membership_event": "membership.joined",
        "event_date": "2023-05-22T13:27:24-04:00",
    },
    # Pugsley
    {
        "membership_id": "membership-b1c2d3e4-f5g6-h7i8-j9k0-l1m2n3o4p5q6",
        "household_id": "household-2af2-90d3-5efd-9c3e-1f2b4c5d6e7f",
        "member_id": "member-1u2v3w4x-5y6z-7a8b-9c0d-1e2f3g4h5i6j",
        "membership_event": "membership.joined",
        "event_date": "2023-05-22T13:29:51-04:00",
    },
    # Lurch
    {
        "membership_id": "membership-d3e4f5g6-h7i8-j9k0-l1m2-n3o4p5q6r7s8",
        "household_id": "household-2af2-90d3-5efd-9c3e-1f2b4c5d6e7f",
        "member_id": "member-5y6z7a8b-9c0d-1e2f-3g4h-5i6j7k8l9m0n",
        "membership_event": "membership.joined",
        "event_date": "2023-05-22T13:32:18-04:00",
    },
    # Thing
    {
        "membership_id": "membership-f5g6h7i8-j9k0-l1m2-n3o4-p5q6r7s8t9u0",
        "household_id": "household-2af2-90d3-5efd-9c3e-1f2b4c5d6e7f",
        "member_id": "member-9c0d1e2f-3g4h-5i6j-7k8l-9m0n1o2p3q4r",
        "membership_event": "membership.joined",
        "event_date": "2023-05-22T13:34:45-04:00",
    },
    # Wednesday leaves the household.
    {
        "membership_id": "membership-627ce6e1-8c75-5865-9f2a-56f31ce7229c",
        "household_id": "household-2af2-90d3-5efd-9c3e-1f2b4c5d6e7f",
        "member_id": "member-9s0t1u2v-3w4x-5y6z-7a8b-9c0d1e2f3g4h",
        "membership_event": "membership.left",
        "event_date": "2025-09-01T09:15:00-04:00",
    },
    # Lurch leaves.
    {
        "membership_id": "membership-dc333035-c505-5499-a6fc-a16fcec17911",
        "household_id": "household-2af2-90d3-5efd-9c3e-1f2b4c5d6e7f",
        "member_id": "member-5y6z7a8b-9c0d-1e2f-3g4h-5i6j7k8l9m0n",
        "membership_event": "membership.left",
        "event_date": "2025-11-03T11:20:00-05:00",
    },
    # Lurch rejoins the household.
    {
        "membership_id": "membership-b2505f6d-f39a-57c0-89e9-27dfc3583ba3",
        "household_id": "household-2af2-90d3-5efd-9c3e-1f2b4c5d6e7f",
        "member_id": "member-5y6z7a8b-9c0d-1e2f-3g4h-5i6j7k8l9m0n",
        "membership_event": "membership.joined",
        "event_date": "2026-02-16T14:05:00-05:00",
    },
    # The Potts (Chitty Chitty Bang Bang)
    # Caractacus
    {
        "membership_id": "membership-f3a0fd1f-60a5-5e06-b640-bc238483f8a8",
        "household_id": "household-3b4c5d6e-7f8g-9h0i-1j2k-3l4m5n6o7p8q",
        "member_id": "member-3g4h5i6j-7k8l-9m0n-1o2p-3q4r5s6t7u8v",
        "membership_event": "membership.joined",
        "event_date": "2023-04-15T10:30:00+01:00",
    },
    # Truly Scrumptious
    {
        "membership_id": "membership-c2e9e41e-268a-5cf0-bd51-df2c6b79973f",
        "household_id": "household-3b4c5d6e-7f8g-9h0i-1j2k-3l4m5n6o7p8q",
        "member_id": "member-7k8l9m0n-1o2p-3q4r-5s6t-7u8v9w0x1y2z",
        "membership_event": "membership.joined",
        "event_date": "2024-08-20T17:15:00+01:00",
    },
    # Bathhouse (Spirited Away)
    # Yubaba
    {
        "membership_id": "membership-ad02e62e-a3bf-5226-a9c4-2fd49d02104c",
        "household_id": "household-4c5d6e7f-8g9h-0i1j-2k3l-4m5n6o7p8q9r",
        "member_id": "member-19a30918-ad1f-5aa4-b969-27376214fde5",
        "membership_event": "membership.joined",
        "event_date": "2021-04-01T08:30:00+09:00",
    },
    # Kamaji
    {
        "membership_id": "membership-fca359dc-4fc4-533e-b8f4-ab1641d97e03",
        "household_id": "household-4c5d6e7f-8g9h-0i1j-2k3l-4m5n6o7p8q9r",
        "member_id": "member-1i2j3k4l-5m6n-7o8p-9q0r-1s2t3u4v5w6x",
        "membership_event": "membership.joined",
        "event_date": "2021-04-02T06:15:00+09:00",
    },
    # Lin
    {
        "membership_id": "membership-1ec8d3fc-0c7d-5610-8fc6-08ac32b89940",
        "household_id": "household-4c5d6e7f-8g9h-0i1j-2k3l-4m5n6o7p8q9r",
        "member_id": "member-7e8f9g0h-1i2j-3k4l-5m6n-7o8p9q0r1s2t",
        "membership_event": "membership.joined",
        "event_date": "2022-06-15T09:45:00+09:00",
    },
    # Haku
    {
        "membership_id": "membership-f7963c23-ccd0-5cf4-b5b1-ede6e5335a9f",
        "household_id": "household-4c5d6e7f-8g9h-0i1j-2k3l-4m5n6o7p8q9r",
        "member_id": "member-db613e72-e8c3-539a-a680-e7f5efc710b7",
        "membership_event": "membership.joined",
        "event_date": "2023-09-04T12:10:00+09:00",
    },
]
