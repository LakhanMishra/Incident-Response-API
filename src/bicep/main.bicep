targetScope = 'resourceGroup'

@description('Location')
param location string = resourceGroup().location

@description('Base name prefix')
param baseName string

@description('SKU for AI Search')
param searchSku string = 'basic'

var rgName = resourceGroup().name

// Log Analytics + App Insights
module la 'modules/log-analytics.bicep' = {
  name: 'la'
  params: { baseName: baseName }
}

module ai 'modules/app-insights.bicep' = {
  name: 'ai'
  params: {
    baseName: baseName
    workspaceId: la.outputs.workspaceId
  }
}

// Storage
module st 'modules/storage.bicep' = {
  name: 'st'
  params: { baseName: baseName }
}

// Cosmos DB
module cosmos 'modules/cosmos.bicep' = {
  name: 'cosmos'
  params: { baseName: baseName }
}

// Service Bus
module sb 'modules/servicebus.bicep' = {
  name: 'sb'
  params: { baseName: baseName }
}

// Azure AI Search
module search 'modules/search.bicep' = {
  name: 'search'
  params: {
    baseName: baseName
    sku: searchSku
  }
}

// WebApp + FunctionApp placeholders (hook up to ACR in real pipeline)
