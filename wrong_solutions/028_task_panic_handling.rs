// Representative WRONG solution for Exercise 028 - 태스크 내부 panic 처리
// This file exists only for grader verification; it must fail the tests.
pub async fn run_maybe_panics(should_panic: bool) -> Result<u32, String> {
    let handle = tokio::spawn(async move {
        if should_panic {
            panic!("boom from spawned task");
        }
        7
    });
    // Wrong: unwrap lets the JoinError escape as a panic in the caller.
    Ok(handle.await.unwrap())
}
