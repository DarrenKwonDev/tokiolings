// Reference solution for Exercise 011 - Future의 Output
async fn number() -> i32 {
    40 + 2
}

async fn label() -> &'static str {
    "tokio"
}

async fn flag() -> bool {
    true
}

pub async fn collect_outputs() -> (i32, &'static str, bool) {
    let n = number().await;
    let s = label().await;
    let b = flag().await;
    (n, s, b)
}
