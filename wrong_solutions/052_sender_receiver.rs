// Representative WRONG solution for Exercise 052 - Sender와 Receiver
// This file exists only for grader verification; it must fail the tests.
use tokio::sync::mpsc;

pub async fn roundtrip_value(value: i32) -> i32 {
    // Wrong: creates a channel but returns the unmodified input.
    let (_tx, _rx) = mpsc::channel::<i32>(1);
    value
}
