# Skyscraper loader first draft — UNVERIFIED

Drafts the first 440 bytes of the Skyscraper arena loader at `0x80075CB4`, through its return at `0x80075E6C`: geometry lookup, player-model angle copy, environment setup, 24 repeated model-data copies, BAD asset load, and completion flag.

The inventory groups a 2,680-byte span at this address, but assembly shows a return before following adjacent routines. This draft covers only the identified 440-byte function. It is UNVERIFIED and has not been built or compared with the DOL.
