# Vendor database contract, section 4

4.1 Each client account may hold at most 2 connections. Further connections are refused.

4.2 Vendor maintenance jobs lock shelf rows in an unspecified order. A client transaction may be ended with a deadlock error at any time. The client must repeat the transaction, up to 5 times, with an increasing pause.
