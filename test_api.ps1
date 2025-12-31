$body = @{
    origin = 'New York'
    destination = 'Boston'
    user = 'testuser'
} | ConvertTo-Json

try {
    $response = Invoke-WebRequest -Uri 'http://127.0.0.1:8004/transport/requests' -Method POST -Body $body -ContentType 'application/json' -UseBasicParsing
    Write-Output "Status: $($response.StatusCode)"
    Write-Output "Response: $($response.Content)"
} catch {
    Write-Output "Error: $_"
    Write-Output "Response: $($_.Exception.Response)"
}

