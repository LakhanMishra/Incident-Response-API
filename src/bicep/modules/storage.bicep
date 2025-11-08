param baseName string
resource st 'Microsoft.Storage/storageAccounts@2023-01-01' = {
  name: toLower('${baseName}st')
  location: resourceGroup().location
  sku: { name: 'Standard_LRS' }
  kind: 'StorageV2'
}
output accountUrl string = 'https://${st.name}.blob.core.windows.net'
