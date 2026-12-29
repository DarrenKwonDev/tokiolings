// Reference solution for Exercise 039 - 'static bound
use tokio::task::JoinHandle;

pub fn spawn_owned(text: &str) -> JoinHandle<String> {
    let owned = text.to_owned();
    tokio::spawn(async move { owned })
}
