param baseName string
param sku string = 'basic'
resource si 'Microsoft.Search/searchServices@2023-11-01' = {
  name: '${baseName}-search'
  location: resourceGroup().location
  sku: { name: sku }
  properties: { replicaCount: 1, partitionCount: 1, hostingMode: 'default' }
}
output endpoint string = 'https://${si.name}.search.windows.net'
