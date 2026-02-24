# Mapping of infrastructure resource types to diagrams library icons

AZURE_RESOURCE_MAP = {
    # Compute
    "microsoft.compute/virtualmachines": "diagrams.azure.compute.VM",
    "microsoft.compute/virtualmachinescalesets": "diagrams.azure.compute.VMScaleSet",
    "microsoft.compute/availabilitysets": "diagrams.azure.compute.AvailabilitySets",
    "microsoft.web/sites": "diagrams.azure.compute.AppServices",
    "microsoft.web/serverfarms": "diagrams.azure.compute.AppServicePlans",
    "microsoft.web/sites/functions": "diagrams.azure.compute.FunctionApps",

    # Network
    "microsoft.network/virtualnetworks": "diagrams.azure.network.VirtualNetworks",
    "microsoft.network/subnets": "diagrams.azure.network.Subnets",
    "microsoft.network/loadbalancers": "diagrams.azure.network.LoadBalancers",
    "microsoft.network/applicationgateways": "diagrams.azure.network.ApplicationGateway",
    "microsoft.network/frontdoors": "diagrams.azure.network.FrontDoors",
    "microsoft.network/publicipaddresses": "diagrams.azure.network.PublicIpAddresses",
    "microsoft.network/networkinterfaces": "diagrams.azure.network.NetworkInterfaces",
    "microsoft.network/networksecuritygroups": "diagrams.azure.network.NetworkSecurityGroupsClassic",
    "microsoft.network/privateendpoints": "diagrams.azure.network.PrivateEndpoint",
    "microsoft.network/azurefirewalls": "diagrams.azure.network.AzureFirewall",

    # Database
    "microsoft.sql/servers": "diagrams.azure.database.SQLServers",
    "microsoft.sql/servers/databases": "diagrams.azure.database.SQLDatabases",
    "microsoft.documentdb/databaseaccounts": "diagrams.azure.database.CosmosDb",

    # Storage
    "microsoft.storage/storageaccounts": "diagrams.azure.storage.StorageAccounts",
    "microsoft.storage/storageaccounts/blobservices": "diagrams.azure.storage.BlobStorage",

    # Security
    "microsoft.keyvault/vaults": "diagrams.azure.security.KeyVaults",

    # Identity
    "microsoft.managedidentity/userassignedidentities": "diagrams.azure.identity.ManagedIdentities",

    # Integration
    "microsoft.servicebus/namespaces": "diagrams.azure.integration.ServiceBus",

    # Monitoring
    "microsoft.operationalinsights/workspaces": "diagrams.azure.analytics.LogAnalyticsWorkspaces",
    "microsoft.insights/components": "diagrams.azure.devops.ApplicationInsights",
}

TERRAFORM_RESOURCE_MAP = {
    # Compute
    "azurerm_virtual_machine": "diagrams.azure.compute.VM",
    "azurerm_linux_virtual_machine": "diagrams.azure.compute.VM",
    "azurerm_windows_virtual_machine": "diagrams.azure.compute.VM",
    "azurerm_app_service": "diagrams.azure.compute.AppServices",
    "azurerm_app_service_plan": "diagrams.azure.compute.AppServicePlans",
    "azurerm_function_app": "diagrams.azure.compute.FunctionApps",

    # Network
    "azurerm_virtual_network": "diagrams.azure.network.VirtualNetworks",
    "azurerm_subnet": "diagrams.azure.network.Subnets",
    "azurerm_lb": "diagrams.azure.network.LoadBalancers",
    "azurerm_application_gateway": "diagrams.azure.network.ApplicationGateway",
    "azurerm_public_ip": "diagrams.azure.network.PublicIpAddresses",
    "azurerm_network_interface": "diagrams.azure.network.NetworkInterfaces",
    "azurerm_network_security_group": "diagrams.azure.network.NetworkSecurityGroupsClassic",
    "azurerm_private_endpoint": "diagrams.azure.network.PrivateEndpoint",
    "azurerm_firewall": "diagrams.azure.network.AzureFirewall",

    # Database
    "azurerm_sql_server": "diagrams.azure.database.SQLServers",
    "azurerm_sql_database": "diagrams.azure.database.SQLDatabases",
    "azurerm_cosmosdb_account": "diagrams.azure.database.CosmosDb",

    # Storage
    "azurerm_storage_account": "diagrams.azure.storage.StorageAccounts",

    # Security
    "azurerm_key_vault": "diagrams.azure.security.KeyVaults",

    # Integration
    "azurerm_servicebus_namespace": "diagrams.azure.integration.ServiceBus",

    # Monitoring
    "azurerm_log_analytics_workspace": "diagrams.azure.analytics.LogAnalyticsWorkspaces",
    "azurerm_application_insights": "diagrams.azure.devops.ApplicationInsights",
}
