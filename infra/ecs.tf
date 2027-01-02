variable "server_key" {
  type      = string
  sensitive = true
}

# Logs
resource "aws_cloudwatch_log_group" "mcp" {
  name              = "/ecs/datautility-mcp"
  retention_in_days = 7
}

# Server key
resource "aws_secretsmanager_secret" "server_key" {
  name                    = "mcp/server-key"
  recovery_window_in_days = 0
}

resource "aws_secretsmanager_secret_version" "server_key" {
  secret_id     = aws_secretsmanager_secret.server_key.id
  secret_string = var.server_key
}

# Permissions ECS needs to start a task
resource "aws_iam_role" "execution" {
  name = "mcp-ecs-execution"
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Principal = { Service = "ecs-tasks.amazonaws.com" }
      Action    = "sts:AssumeRole"
    }]
  })
}

resource "aws_iam_role_policy_attachment" "execution" {
  role       = aws_iam_role.execution.name
  policy_arn = "arn:aws:iam::aws:policy/service-role/AmazonECSTaskExecutionRolePolicy"
}

resource "aws_iam_role_policy" "read_secret" {
  name = "read-server-key"
  role = aws_iam_role.execution.id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect   = "Allow"
      Action   = "secretsmanager:GetSecretValue"
      Resource = aws_secretsmanager_secret.server_key.arn
    }]
  })
}

# ECS
resource "aws_ecs_cluster" "main" {
  name = "mcp-cluster"
  setting {
    name  = "containerInsights"
    value = "enabled"
  }
}

resource "aws_ecs_task_definition" "mcp" {
  family                   = "datautility-mcp"
  requires_compatibilities = ["FARGATE"]
  network_mode             = "awsvpc"
  cpu                      = 256
  memory                   = 512
  execution_role_arn       = aws_iam_role.execution.arn

  container_definitions = jsonencode([{
    name         = "mcp"
    image        = "${aws_ecr_repository.server.repository_url}:v1"
    portMappings = [{ containerPort = 8001 }]
    secrets = [{
      name      = "DATAUTILITY_MCP_SERVER_KEY"
      valueFrom = aws_secretsmanager_secret.server_key.arn
    }]
    logConfiguration = {
      logDriver = "awslogs"
      options = {
        "awslogs-group"         = aws_cloudwatch_log_group.mcp.name
        "awslogs-region"        = "us-east-1"
        "awslogs-stream-prefix" = "mcp"
      }
    }
  }])
}

resource "aws_ecs_service" "mcp" {
  name            = "datautility-mcp"
  cluster         = aws_ecs_cluster.main.id
  task_definition = aws_ecs_task_definition.mcp.arn
  desired_count   = 2
  launch_type     = "FARGATE"

  network_configuration {
    subnets         = aws_subnet.private[*].id
    security_groups = [aws_security_group.task.id]
  }

  load_balancer {
    target_group_arn = aws_lb_target_group.mcp.arn
    container_name   = "mcp"
    container_port   = 8001
  }
  
  lifecycle {
    ignore_changes = [desired_count]
  }

  depends_on = [
    aws_lb_listener.http,
    aws_iam_role_policy.read_secret,
    aws_iam_role_policy_attachment.execution,
    aws_secretsmanager_secret_version.server_key,
  ]
  
}