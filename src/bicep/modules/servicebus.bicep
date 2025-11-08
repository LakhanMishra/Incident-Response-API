param baseName string
resource ns 'Microsoft.ServiceBus/namespaces@2022-10-01-preview' = {
  name: '${baseName}-sb'
  location: resourceGroup().location
  sku: { name: 'Standard' }
}
resource q 'Microsoft.ServiceBus/namespaces/queues@2022-10-01-preview' = {
  name: '${ns.name}/incidents'
  properties: { enablePartitioning: true }
}
output fqns string = '${ns.name}.servicebus.windows.net'
