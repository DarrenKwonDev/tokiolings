// Representative WRONG solution for Exercise 043 - LocalSet과 spawn_local
// This file exists only for grader verification; it must fail the tests.
use std::rc::Rc;

pub async fn local_tasks(values: Vec<u32>) -> (u32, usize) {
    // Wrong: Rc is !Send, so tokio::spawn (which requires Send) cannot compile.
    let shared = Rc::new(values);
    let first_data = Rc::clone(&shared);
    let first = tokio::spawn(async move { first_data.iter().sum::<u32>() });
    let second_data = Rc::clone(&shared);
    let second = tokio::spawn(async move { second_data.iter().sum::<u32>() });
    let a = first.await.unwrap();
    let b = second.await.unwrap();
    (a + b, 1)
}
