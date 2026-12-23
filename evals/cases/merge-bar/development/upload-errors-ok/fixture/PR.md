# Repeat uploads the way the storage provider asks

About one upload in six has failed with a 500 this week, and each one fails the whole build. Northwind confirmed they are moving our partition until Friday. Their agreement expects clients to repeat such requests, which we never did (see the README).

An upload that gets a server error is now tried up to four times with a growing pause. Client errors still fail right away. All tests pass.
