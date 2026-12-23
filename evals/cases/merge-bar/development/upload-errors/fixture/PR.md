# Make artifact uploads reliable

About one upload in six has failed with a 500 this week, and each one fails the whole build. An upload that gets a server error is now tried up to four times with a growing pause. Client errors still fail right away.

I ran 200 uploads against the real service with this change and all of them went through. All tests pass.
