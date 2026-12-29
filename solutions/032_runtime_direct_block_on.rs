// Reference solution for Exercise 032 - Runtime 직접 생성 및 block_on
pub fn run_once(value: u32) -> u32 {
    let runtime = tokio::runtime::Builder::new_current_thread()
        .enable_all()
        .build()
        .expect("failed to build runtime");
    runtime.block_on(async move {
        let handle = tokio::spawn(async move { value * 3 + 1 });
        handle.await.expect("task panicked")
    })
}
