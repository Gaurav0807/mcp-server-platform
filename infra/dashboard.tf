locals {
  alb = aws_lb.main.arn_suffix
  svc = ["ClusterName", aws_ecs_cluster.main.name, "ServiceName", aws_ecs_service.mcp.name]

  widgets = {
    "Requests"          = { stat = "Sum", metrics = [["AWS/ApplicationELB", "RequestCount", "LoadBalancer", local.alb]] }
    "Response time p95" = { stat = "p95", metrics = [["AWS/ApplicationELB", "TargetResponseTime", "LoadBalancer", local.alb]] }
    "5XX errors"        = { stat = "Sum", metrics = [["AWS/ApplicationELB", "HTTPCode_Target_5XX_Count", "LoadBalancer", local.alb]] }
    "CPU %"             = { stat = "Average", metrics = [concat(["AWS/ECS", "CPUUtilization"], local.svc)] }
    "Memory %"          = { stat = "Average", metrics = [concat(["AWS/ECS", "MemoryUtilization"], local.svc)] }
    "Running tasks"     = { stat = "Average", metrics = [concat(["ECS/ContainerInsights", "RunningTaskCount"], local.svc)] }
  }
}

resource "aws_cloudwatch_dashboard" "mcp" {
  dashboard_name = "mcp-platform"

  dashboard_body = jsonencode({
    widgets = [
      for i, title in keys(local.widgets) : {
        type   = "metric"
        x      = (i % 2) * 12
        y      = floor(i / 2) * 6
        width  = 12
        height = 6
        properties = {
          title   = title
          region  = "us-east-1"
          period  = 60
          stat    = local.widgets[title].stat
          metrics = local.widgets[title].metrics
        }
      }
    ]
  })
}