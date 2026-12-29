// Reference solution for Exercise 016 - await 기본 사용
async fn value(n: i32) -> i32 {
    n * 2
}

pub async fn sequential_values() -> Vec<i32> {
    let one = value(1).await;
    let two = value(2).await;
    let three = value(3).await;
    vec![one, two, three]
}
