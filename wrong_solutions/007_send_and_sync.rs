// Representative WRONG solution for Exercise 007 - Send와 Sync
// This file exists only for grader verification; it must fail the tests.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct SendSyncAnswers {
    pub rc_send: bool,
    pub rc_sync: bool,
    pub cell_send: bool,
    pub cell_sync: bool,
    pub arc_mutex_send: bool,
    pub arc_mutex_sync: bool,
    pub mutex_guard_send: bool,
}

pub fn answers() -> SendSyncAnswers {
    // Wrong: assumes any interior mutability type is Sync, and that a lock guard can move.
    SendSyncAnswers {
        rc_send: false,
        rc_sync: false,
        cell_send: true,
        cell_sync: true,
        arc_mutex_send: true,
        arc_mutex_sync: true,
        mutex_guard_send: true,
    }
}
