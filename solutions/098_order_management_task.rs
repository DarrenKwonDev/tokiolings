// Reference solution for Exercise 098 - Order Management Task
use std::collections::BTreeMap;
use tokio::sync::{mpsc, oneshot};

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Side {
    Buy,
    Sell,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Order {
    pub id: u64,
    pub side: Side,
    pub price: i64,
    pub qty: u64,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub enum ExecutionReport {
    Accepted { order_id: u64 },
    Rejected { order_id: u64, reason: String },
    Cancelled { order_id: u64 },
}

pub enum OrderCommand {
    New(Order),
    Cancel { id: u64, reply: oneshot::Sender<bool> },
    OpenOrders { reply: oneshot::Sender<Vec<Order>> },
}

async fn emit(
    reports: &mpsc::Sender<ExecutionReport>,
    report: ExecutionReport,
) -> Result<(), String> {
    reports
        .send(report)
        .await
        .map_err(|_| "report receiver dropped".to_string())
}

pub async fn run_oms(
    mut commands: mpsc::Receiver<OrderCommand>,
    reports: mpsc::Sender<ExecutionReport>,
) -> Result<(), String> {
    let mut open: BTreeMap<u64, Order> = BTreeMap::new();
    while let Some(command) = commands.recv().await {
        match command {
            OrderCommand::New(order) => {
                let rejection = if order.price <= 0 {
                    Some("invalid price")
                } else if order.qty == 0 {
                    Some("invalid qty")
                } else if open.contains_key(&order.id) {
                    Some("duplicate id")
                } else {
                    None
                };
                if let Some(reason) = rejection {
                    emit(
                        &reports,
                        ExecutionReport::Rejected {
                            order_id: order.id,
                            reason: reason.to_string(),
                        },
                    )
                    .await?;
                    continue;
                }
                let order_id = order.id;
                open.insert(order_id, order);
                emit(&reports, ExecutionReport::Accepted { order_id }).await?;
            }
            OrderCommand::Cancel { id, reply } => {
                let removed = open.remove(&id).is_some();
                let _ = reply.send(removed);
                if removed {
                    emit(&reports, ExecutionReport::Cancelled { order_id: id }).await?;
                }
            }
            OrderCommand::OpenOrders { reply } => {
                let orders: Vec<Order> = open.values().cloned().collect();
                let _ = reply.send(orders);
            }
        }
    }
    Ok(())
}
