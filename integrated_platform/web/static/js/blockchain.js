(function() {

const { apiRequest, showNotification, formatTimestamp, formatHash, openModal, closeModal } = window.BlockchainPlatform;

// Load blockchain data
async function loadBlockchain() {
    try {
        const data = await apiRequest('/api/blockchain/full');

        // Update chain info
        document.getElementById('chain-blocks').textContent = data.chain.length;
        const totalTx = data.chain.reduce((sum, block) => sum + block.transactions.length, 0);
        document.getElementById('chain-transactions').textContent = totalTx;
        document.getElementById('chain-pending').textContent = data.pending_transactions.length;

        // Validate chain (simple check)
        const isValid = validateChain(data.chain);
        document.getElementById('chain-validity').textContent = isValid ? '✓ Valid' : '✗ Invalid';
        document.getElementById('chain-validity').style.color = isValid ? 'var(--success)' : 'var(--danger)';

        // Calculate and display performance metrics
        calculatePerformanceMetrics(data.chain);

        // Display blocks
        displayBlocks(data.chain);
    } catch (error) {
        console.error('Failed to load blockchain:', error);
        showNotification('Failed to load blockchain data', 'error');
    }
}

// Simple chain validation
function validateChain(chain) {
    for (let i = 1; i < chain.length; i++) {
        const current = chain[i];
        const previous = chain[i - 1];

        if (current.previous_hash !== previous.block_hash) {
            return false;
        }
    }
    return true;
}

// Calculate performance metrics
function calculatePerformanceMetrics(chain) {
    if (chain.length < 2) {
        document.getElementById('avg-block-time').textContent = 'N/A';
        document.getElementById('avg-tx-per-block').textContent = 'N/A';
        document.getElementById('chain-size').textContent = '0';
        document.getElementById('throughput').textContent = '0';
        return;
    }

    // Calculate average block time (excluding genesis block)
    let totalBlockTime = 0;
    for (let i = 2; i < chain.length; i++) {
        const timeDiff = chain[i].timestamp - chain[i - 1].timestamp;
        totalBlockTime += timeDiff;
    }
    const avgBlockTime = chain.length > 2 ? (totalBlockTime / (chain.length - 2)).toFixed(2) : 0;
    document.getElementById('avg-block-time').textContent = avgBlockTime;

    // Calculate average transactions per block
    const totalTx = chain.reduce((sum, block) => sum + block.transactions.length, 0);
    const avgTxPerBlock = (totalTx / chain.length).toFixed(2);
    document.getElementById('avg-tx-per-block').textContent = avgTxPerBlock;

    // Calculate chain size (approximate)
    const chainSize = (JSON.stringify(chain).length / 1024).toFixed(2);
    document.getElementById('chain-size').textContent = chainSize;

    // Calculate throughput (transactions per minute)
    if (chain.length > 1) {
        const timeSpan = (chain[chain.length - 1].timestamp - chain[1].timestamp) / 60; // in minutes
        const throughput = timeSpan > 0 ? (totalTx / timeSpan).toFixed(2) : 0;
        document.getElementById('throughput').textContent = throughput;
    } else {
        document.getElementById('throughput').textContent = '0';
    }

    // Calculate transaction latency
    calculateTransactionLatency(chain);

    // Display transaction distribution
    displayTransactionDistribution(chain);

    // Display recent performance
    displayRecentPerformance(chain);
}

// Calculate transaction latency
function calculateTransactionLatency(chain) {
    const latencies = [];

    // Calculate latency for each transaction
    // Latency = time from transaction creation to block inclusion
    for (let i = 1; i < chain.length; i++) {
        const block = chain[i];
        block.transactions.forEach(tx => {
            // Latency is the difference between block timestamp and transaction timestamp
            const latency = block.timestamp - tx.timestamp;
            if (latency >= 0) {
                latencies.push(latency);
            }
        });
    }

    if (latencies.length === 0) {
        document.getElementById('avg-tx-latency').textContent = 'N/A';
        document.getElementById('min-tx-latency').textContent = 'N/A';
        document.getElementById('max-tx-latency').textContent = 'N/A';
        document.getElementById('latency-avg-detail').textContent = 'N/A';
        document.getElementById('latency-median').textContent = 'N/A';
        document.getElementById('latency-p95').textContent = 'N/A';
        document.getElementById('latency-p99').textContent = 'N/A';
        return;
    }

    // Sort latencies for percentile calculations
    const sortedLatencies = [...latencies].sort((a, b) => a - b);

    // Calculate statistics
    const avgLatency = (latencies.reduce((sum, l) => sum + l, 0) / latencies.length).toFixed(2);
    const minLatency = Math.min(...latencies).toFixed(2);
    const maxLatency = Math.max(...latencies).toFixed(2);
    const medianLatency = getPercentile(sortedLatencies, 50).toFixed(2);
    const p95Latency = getPercentile(sortedLatencies, 95).toFixed(2);
    const p99Latency = getPercentile(sortedLatencies, 99).toFixed(2);

    // Update metric cards
    document.getElementById('avg-tx-latency').textContent = avgLatency;
    document.getElementById('min-tx-latency').textContent = minLatency;
    document.getElementById('max-tx-latency').textContent = maxLatency;

    // Update detailed stats
    document.getElementById('latency-avg-detail').textContent = `${avgLatency}s`;
    document.getElementById('latency-median').textContent = `${medianLatency}s`;
    document.getElementById('latency-p95').textContent = `${p95Latency}s`;
    document.getElementById('latency-p99').textContent = `${p99Latency}s`;

    // Display latency histogram
    displayLatencyHistogram(latencies);
}

// Get percentile value
function getPercentile(sortedArray, percentile) {
    const index = Math.ceil((percentile / 100) * sortedArray.length) - 1;
    return sortedArray[Math.max(0, index)];
}

// Display latency histogram
function displayLatencyHistogram(latencies) {
    if (latencies.length === 0) {
        document.getElementById('latency-histogram').innerHTML = '<p>No latency data available</p>';
        return;
    }

    // Create buckets (0-1s, 1-2s, 2-3s, 3-5s, 5-10s, 10+s)
    const buckets = [
        { label: '0-1s', min: 0, max: 1, count: 0 },
        { label: '1-2s', min: 1, max: 2, count: 0 },
        { label: '2-3s', min: 2, max: 3, count: 0 },
        { label: '3-5s', min: 3, max: 5, count: 0 },
        { label: '5-10s', min: 5, max: 10, count: 0 },
        { label: '10+s', min: 10, max: Infinity, count: 0 }
    ];

    // Count latencies in each bucket
    latencies.forEach(latency => {
        for (const bucket of buckets) {
            if (latency >= bucket.min && latency < bucket.max) {
                bucket.count++;
                break;
            }
        }
    });

    const maxCount = Math.max(...buckets.map(b => b.count));

    const histogramHtml = buckets.map(bucket => {
        const percentage = maxCount > 0 ? (bucket.count / maxCount * 100) : 0;
        const barColor = getLatencyColor(bucket.min);

        return `
            <div class="histogram-bar">
                <div class="histogram-label">
                    <span>${bucket.label}</span>
                    <span>${bucket.count} tx</span>
                </div>
                <div class="histogram-bar-container">
                    <div class="histogram-bar-fill" style="width: ${percentage}%; background: ${barColor}"></div>
                </div>
            </div>
        `;
    }).join('');

    document.getElementById('latency-histogram').innerHTML = histogramHtml;
}

// Get color based on latency value
function getLatencyColor(latency) {
    if (latency < 1) return 'linear-gradient(90deg, #2ecc71, #27ae60)'; // Green
    if (latency < 2) return 'linear-gradient(90deg, #3498db, #2980b9)'; // Blue
    if (latency < 3) return 'linear-gradient(90deg, #f39c12, #e67e22)'; // Orange
    if (latency < 5) return 'linear-gradient(90deg, #e74c3c, #c0392b)'; // Red
    return 'linear-gradient(90deg, #95a5a6, #7f8c8d)'; // Gray
}

// Display transaction distribution
function displayTransactionDistribution(chain) {
    const txTypes = {};

    chain.forEach(block => {
        block.transactions.forEach(tx => {
            txTypes[tx.type] = (txTypes[tx.type] || 0) + 1;
        });
    });

    const total = Object.values(txTypes).reduce((sum, count) => sum + count, 0);

    if (total === 0) {
        document.getElementById('tx-distribution').innerHTML = '<p>No transactions yet</p>';
        return;
    }

    const distributionHtml = Object.entries(txTypes)
        .sort((a, b) => b[1] - a[1])
        .map(([type, count]) => {
            const percentage = ((count / total) * 100).toFixed(1);
            return `
                <div class="tx-type-bar">
                    <div class="tx-type-label">
                        <span>${type.replace(/_/g, ' ')}</span>
                        <span>${count} (${percentage}%)</span>
                    </div>
                    <div class="tx-type-progress">
                        <div class="tx-type-fill" style="width: ${percentage}%"></div>
                    </div>
                </div>
            `;
        }).join('');

    document.getElementById('tx-distribution').innerHTML = distributionHtml;
}

// Display recent performance
function displayRecentPerformance(chain) {
    const recentBlocks = chain.slice(-5).reverse(); // Last 5 blocks

    if (recentBlocks.length === 0) {
        document.getElementById('recent-performance').innerHTML = '<tr><td colspan="7">No blocks yet</td></tr>';
        return;
    }

    const performanceHtml = recentBlocks.map((block) => {
        const prevBlock = chain[block.index - 1];
        const miningTime = prevBlock ? ((block.timestamp - prevBlock.timestamp).toFixed(2)) : 'N/A';
        const hashRate = block.nonce > 0 && prevBlock ? (block.nonce / (block.timestamp - prevBlock.timestamp)).toFixed(0) : 'N/A';

        // Calculate throughput for this block (tx/min)
        let throughput = 'N/A';
        if (prevBlock && miningTime !== 'N/A') {
            const timeInMinutes = parseFloat(miningTime) / 60;
            throughput = timeInMinutes > 0 ? (block.transactions.length / timeInMinutes).toFixed(2) : '0.00';
        }

        // Calculate average latency for transactions in this block
        let avgLatency = 'N/A';
        if (block.transactions.length > 0) {
            const latencies = block.transactions.map(tx => block.timestamp - tx.timestamp);
            const validLatencies = latencies.filter(l => l >= 0);
            if (validLatencies.length > 0) {
                const sum = validLatencies.reduce((acc, l) => acc + l, 0);
                avgLatency = (sum / validLatencies.length).toFixed(2);
            }
        }

        // Color code latency
        let latencyClass = '';
        if (avgLatency !== 'N/A') {
            const latencyValue = parseFloat(avgLatency);
            if (latencyValue < 1) latencyClass = 'latency-excellent';
            else if (latencyValue < 2) latencyClass = 'latency-good';
            else if (latencyValue < 3) latencyClass = 'latency-acceptable';
            else if (latencyValue < 5) latencyClass = 'latency-slow';
            else latencyClass = 'latency-critical';
        }

        return `
            <tr>
                <td><strong>#${block.index}</strong></td>
                <td>${block.transactions.length}</td>
                <td>${miningTime}s</td>
                <td>${hashRate} H/s</td>
                <td>${throughput} tx/min</td>
                <td class="${latencyClass}">${avgLatency}s</td>
                <td>${formatTimestamp(block.timestamp)}</td>
            </tr>
        `;
    }).join('');

    document.getElementById('recent-performance').innerHTML = performanceHtml;
}

// Display blocks
function displayBlocks(blocks) {
    const container = document.getElementById('blocks-container');
    
    if (blocks.length === 0) {
        container.innerHTML = '<p class="loading">No blocks in chain</p>';
        return;
    }

    container.innerHTML = blocks.reverse().map(block => `
        <div class="block-card ${block.index === 0 ? 'genesis' : ''}" onclick="showBlockDetails(${block.index})">
            <div class="block-header">
                <span class="block-index">
                    ${block.index === 0 ? '<i class="fas fa-star"></i> Genesis Block' : `Block #${block.index}`}
                </span>
                <span style="color: var(--gray);">
                    <i class="fas fa-exchange-alt"></i> ${block.transactions.length} TX
                </span>
            </div>
            <div class="block-info">
                <div class="block-info-item">
                    <span class="label">Timestamp</span>
                    <span class="value">${formatTimestamp(block.timestamp)}</span>
                </div>
                <div class="block-info-item">
                    <span class="label">Nonce</span>
                    <span class="value">${block.nonce}</span>
                </div>
                <div class="block-info-item">
                    <span class="label">Block Hash</span>
                    <span class="value">${formatHash(block.block_hash, 20)}</span>
                </div>
                <div class="block-info-item">
                    <span class="label">Previous Hash</span>
                    <span class="value">${formatHash(block.previous_hash, 20)}</span>
                </div>
            </div>
        </div>
    `).join('');
}

// Show block details
async function showBlockDetails(blockIndex) {
    try {
        const data = await apiRequest('/api/blockchain/full');
        const block = data.chain.find(b => b.index === blockIndex);
        
        if (!block) {
            showNotification('Block not found', 'error');
            return;
        }

        const detailsHtml = `
            <div class="block-details">
                <h4>${block.index === 0 ? 'Genesis Block' : `Block #${block.index}`}</h4>
                <div class="info-grid">
                    <div class="info-item">
                        <span class="label">Timestamp:</span>
                        <span class="value">${formatTimestamp(block.timestamp)}</span>
                    </div>
                    <div class="info-item">
                        <span class="label">Nonce:</span>
                        <span class="value">${block.nonce}</span>
                    </div>
                    <div class="info-item">
                        <span class="label">Block Hash:</span>
                        <span class="value hash" style="cursor: pointer;" onclick="copyToClipboard('${block.block_hash}')">
                            ${block.block_hash}
                        </span>
                    </div>
                    <div class="info-item">
                        <span class="label">Previous Hash:</span>
                        <span class="value hash" style="cursor: pointer;" onclick="copyToClipboard('${block.previous_hash}')">
                            ${block.previous_hash}
                        </span>
                    </div>
                </div>
                
                <h4 style="margin-top: 1.5rem;">Transactions (${block.transactions.length})</h4>
                ${block.transactions.length === 0 ? '<p>No transactions in this block</p>' : `
                    <div class="transactions-list">
                        ${block.transactions.map(tx => `
                            <div class="transaction-item" onclick="showTransactionDetails('${tx.tx_id}')" style="cursor: pointer; padding: 1rem; border: 1px solid var(--light); border-radius: 5px; margin-bottom: 0.5rem;">
                                <strong>${tx.type}</strong> by ${tx.sender}<br>
                                <small>${formatTimestamp(tx.timestamp)}</small><br>
                                <code>${formatHash(tx.tx_id, 32)}</code>
                            </div>
                        `).join('')}
                    </div>
                `}
            </div>
        `;

        document.getElementById('block-details').innerHTML = detailsHtml;
        openModal('block-modal');
    } catch (error) {
        console.error('Failed to load block details:', error);
        showNotification('Failed to load block details', 'error');
    }
}

// Show transaction details
async function showTransactionDetails(txId) {
    try {
        const data = await apiRequest('/api/blockchain/full');
        let transaction = null;
        
        for (const block of data.chain) {
            transaction = block.transactions.find(tx => tx.tx_id === txId);
            if (transaction) break;
        }
        
        if (!transaction) {
            showNotification('Transaction not found', 'error');
            return;
        }

        const detailsHtml = `
            <div class="tx-details">
                <h4>Transaction Details</h4>
                <div class="info-grid">
                    <div class="info-item">
                        <span class="label">Type:</span>
                        <span class="value">${transaction.type}</span>
                    </div>
                    <div class="info-item">
                        <span class="label">Sender:</span>
                        <span class="value">${transaction.sender}</span>
                    </div>
                    <div class="info-item">
                        <span class="label">Timestamp:</span>
                        <span class="value">${formatTimestamp(transaction.timestamp)}</span>
                    </div>
                    <div class="info-item">
                        <span class="label">Transaction ID:</span>
                        <span class="value hash" style="cursor: pointer;" onclick="copyToClipboard('${transaction.tx_id}')">
                            ${transaction.tx_id}
                        </span>
                    </div>
                </div>
                
                <h4 style="margin-top: 1.5rem;">Payload</h4>
                <pre style="background: var(--light); padding: 1rem; border-radius: 5px; overflow-x: auto;">${JSON.stringify(transaction.payload, null, 2)}</pre>
            </div>
        `;

        document.getElementById('tx-details').innerHTML = detailsHtml;
        closeModal('block-modal');
        openModal('tx-modal');
    } catch (error) {
        console.error('Failed to load transaction details:', error);
        showNotification('Failed to load transaction details', 'error');
    }
}

// Make functions global
window.showBlockDetails = showBlockDetails;
window.showTransactionDetails = showTransactionDetails;
window.copyToClipboard = window.BlockchainPlatform.copyToClipboard;

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    loadBlockchain();
    
    // Refresh every 10 seconds
    setInterval(loadBlockchain, 10000);
});

})();