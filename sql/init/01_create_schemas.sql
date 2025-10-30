-- Initialize database schemas and basic tables for the Data Science Toolkit

-- Create schemas for different purposes
CREATE SCHEMA IF NOT EXISTS analytics;
CREATE SCHEMA IF NOT EXISTS synthetic;
CREATE SCHEMA IF NOT EXISTS models;
CREATE SCHEMA IF NOT EXISTS experiments;

-- Create extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pgcrypto";
CREATE EXTENSION IF NOT EXISTS "pg_stat_statements";

-- Analytics schema tables
CREATE TABLE IF NOT EXISTS analytics.datasets (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(255) NOT NULL,
    description TEXT,
    source_type VARCHAR(50) NOT NULL, -- file, api, database, etc.
    source_path TEXT,
    schema_info JSONB,
    profile_info JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    created_by VARCHAR(100) DEFAULT 'system'
);

CREATE TABLE IF NOT EXISTS analytics.data_quality_reports (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    dataset_id UUID REFERENCES analytics.datasets(id),
    report_date DATE NOT NULL,
    quality_score DECIMAL(3,2),
    completeness_score DECIMAL(3,2),
    consistency_score DECIMAL(3,2),
    validity_score DECIMAL(3,2),
    uniqueness_score DECIMAL(3,2),
    issues JSONB,
    recommendations JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS analytics.profile_reports (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    dataset_id UUID REFERENCES analytics.datasets(id),
    report_type VARCHAR(50) NOT NULL, -- comprehensive, minimal, custom
    report_path TEXT,
    summary_stats JSONB,
    column_info JSONB,
    correlations JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Synthetic data schema tables  
CREATE TABLE IF NOT EXISTS synthetic.generation_projects (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(255) NOT NULL,
    description TEXT,
    project_type VARCHAR(50) NOT NULL, -- template, learned, scenario
    base_dataset_id UUID REFERENCES analytics.datasets(id),
    configuration JSONB NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS synthetic.generated_datasets (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    project_id UUID REFERENCES synthetic.generation_projects(id),
    name VARCHAR(255) NOT NULL,
    num_rows INTEGER NOT NULL,
    generation_method VARCHAR(50) NOT NULL, -- ctgan, tvae, gaussian_copula, template
    quality_score DECIMAL(3,2),
    storage_path TEXT,
    metadata JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS synthetic.scenarios (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(255) NOT NULL,
    description TEXT,
    scenario_type VARCHAR(50) NOT NULL, -- growth, decline, seasonal, etc.
    parameters JSONB NOT NULL, -- growth_rate, duration, drivers, etc.
    base_metrics JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    created_by VARCHAR(100) DEFAULT 'system'
);

CREATE TABLE IF NOT EXISTS synthetic.scenario_runs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    scenario_id UUID REFERENCES synthetic.scenarios(id),
    run_date DATE NOT NULL,
    components JSONB, -- which components were generated (revenue, customers, etc.)
    results_summary JSONB,
    validation_results JSONB,
    output_paths JSONB, -- paths to generated files
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Models schema tables
CREATE TABLE IF NOT EXISTS models.model_registry (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(255) NOT NULL,
    version VARCHAR(50) NOT NULL,
    model_type VARCHAR(100) NOT NULL, -- sklearn, pytorch, tensorflow, xgboost, etc.
    framework_version VARCHAR(50),
    purpose VARCHAR(100), -- classification, regression, clustering, etc.
    training_dataset_id UUID REFERENCES analytics.datasets(id),
    performance_metrics JSONB,
    hyperparameters JSONB,
    model_path TEXT, -- path to saved model
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    created_by VARCHAR(100) DEFAULT 'system'
);

CREATE TABLE IF NOT EXISTS models.training_runs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    model_id UUID REFERENCES models.model_registry(id),
    training_dataset_id UUID REFERENCES analytics.datasets(id),
    validation_dataset_id UUID REFERENCES analytics.datasets(id),
    run_config JSONB NOT NULL, -- hyperparameters, training config
    metrics JSONB, -- training metrics, validation metrics
    artifacts JSONB, -- paths to logs, plots, etc.
    training_time_minutes INTEGER,
    status VARCHAR(50) DEFAULT 'running', -- running, completed, failed
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    completed_at TIMESTAMP WITH TIME ZONE
);

CREATE TABLE IF NOT EXISTS models.predictions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    model_id UUID REFERENCES models.model_registry(id),
    input_data JSONB,
    prediction JSONB,
    confidence_score DECIMAL(5,4),
    prediction_date TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    batch_id UUID, -- for batch predictions
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Experiments schema tables
CREATE TABLE IF NOT EXISTS experiments.experiments (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(255) NOT NULL,
    description TEXT,
    experiment_type VARCHAR(50) NOT NULL, -- model_comparison, hyperparameter_tuning, etc.
    status VARCHAR(50) DEFAULT 'active', -- active, completed, archived
    tags JSONB,
    configuration JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    created_by VARCHAR(100) DEFAULT 'system'
);

CREATE TABLE IF NOT EXISTS experiments.experiment_runs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    experiment_id UUID REFERENCES experiments.experiments(id),
    run_name VARCHAR(255),
    parameters JSONB,
    metrics JSONB,
    artifacts JSONB,
    start_time TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    end_time TIMESTAMP WITH TIME ZONE,
    status VARCHAR(50) DEFAULT 'running'
);

-- Create indexes for better performance
CREATE INDEX IF NOT EXISTS idx_datasets_created_at ON analytics.datasets(created_at);
CREATE INDEX IF NOT EXISTS idx_datasets_name ON analytics.datasets(name);
CREATE INDEX IF NOT EXISTS idx_quality_reports_dataset_id ON analytics.data_quality_reports(dataset_id);
CREATE INDEX IF NOT EXISTS idx_generated_datasets_project_id ON synthetic.generated_datasets(project_id);
CREATE INDEX IF NOT EXISTS idx_scenario_runs_scenario_id ON synthetic.scenario_runs(scenario_id);
CREATE INDEX IF NOT EXISTS idx_model_registry_name_version ON models.model_registry(name, version);
CREATE INDEX IF NOT EXISTS idx_training_runs_model_id ON models.training_runs(model_id);
CREATE INDEX IF NOT EXISTS idx_predictions_model_id ON models.predictions(model_id);
CREATE INDEX IF NOT EXISTS idx_experiments_name ON experiments.experiments(name);

-- Create updated_at trigger function
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Apply updated_at triggers
CREATE TRIGGER update_datasets_updated_at BEFORE UPDATE ON analytics.datasets FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_generation_projects_updated_at BEFORE UPDATE ON synthetic.generation_projects FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- Insert some initial data
INSERT INTO analytics.datasets (name, description, source_type, source_path) VALUES
('sample_ecommerce', 'Sample ecommerce dataset for testing', 'generated', 'data/sample_ecommerce_data.csv'),
('sample_financial', 'Sample financial transactions dataset', 'generated', 'data/sample_financial_data.csv')
ON CONFLICT DO NOTHING;

COMMIT;