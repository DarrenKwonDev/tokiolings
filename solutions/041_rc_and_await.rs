// Reference solution for Exercise 041 - Rc와 await
use std::rc::Rc;

pub async fn local_rc_sum(values: Vec<u64>) -> u64 {
    let shared = Rc::new(values);
    let first_data = Rc::clone(&shared);
    let second_data = Rc::clone(&shared);
    let first = async move { first_data.iter().sum::<u64>() };
    let second = async move { second_data.iter().sum::<u64>() };
    let (a, b) = tokio::join!(first, second);
    a + b
}
