// Reference solution for Exercise 073 - Cancellation Safety
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct CancellationSafetyAnswers {
    pub mpsc_recv: bool,
    pub oneshot_receiver: bool,
    pub sleep: bool,
    pub read_exact: bool,
    pub write_all: bool,
}

pub fn answers() -> CancellationSafetyAnswers {
    CancellationSafetyAnswers {
        mpsc_recv: true,
        oneshot_receiver: true,
        sleep: true,
        read_exact: false,
        write_all: false,
    }
}
