// Reference solution for Exercise 028 - 태스크 내부 panic 처리
pub async fn run_maybe_panics(should_panic: bool) -> Result<u32, String> {
    let handle = tokio::spawn(async move {
        if should_panic {
            panic!("boom from spawned task");
        }
        7
    });
    handle.await.map_err(|err| {
        if err.is_panic() {
            format!("task failed: {err}")
        } else {
            format!("task cancelled: {err}")
        }
    })
}
