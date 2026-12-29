// Reference solution for Exercise 043 - LocalSet과 spawn_local
use std::rc::Rc;

pub async fn local_tasks(values: Vec<u32>) -> (u32, usize) {
    let shared = Rc::new(values);
    let local = tokio::task::LocalSet::new();
    local
        .run_until(async {
            let first_data = Rc::clone(&shared);
            let first = tokio::task::spawn_local(async move {
                first_data.iter().sum::<u32>()
            });
            let second_data = Rc::clone(&shared);
            let second = tokio::task::spawn_local(async move {
                second_data.iter().sum::<u32>()
            });
            let owners = Rc::strong_count(&shared);
            let a = first.await.expect("first local task panicked");
            let b = second.await.expect("second local task panicked");
            (a + b, owners)
        })
        .await
}
