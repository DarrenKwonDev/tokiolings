// Representative WRONG solution for Exercise 073 - Cancellation Safety
// This file exists only for grader verification; it must fail the tests.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct CancellationSafetyAnswers {
    pub mpsc_recv: bool,
    pub oneshot_receiver: bool,
    pub sleep: bool,
    pub read_exact: bool,
    pub write_all: bool,
}

pub fn answers() -> CancellationSafetyAnswers {
    // Wrong: assumes all I/O helpers are cancel safe.
    CancellationSafetyAnswers {
        mpsc_recv: true,
        oneshot_receiver: true,
        sleep: true,
        read_exact: true,
        write_all: true,
    }
}
