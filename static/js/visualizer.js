// Main D3.js Visualization Code
class CodeDocumentationVisualizer {
    constructor(containerId) {
        this.container = d3.select(`#${containerId}`);
        this.width = 800;
        this.height = 600;
        this.svg = null;
        this.simulation = null;
        this.nodes = [];
        this.links = [];
        this.selectedNode = null;
        
        // Color schemes for different node types
        this.colors = {
            file: '#3498db',
            class: '#e74c3c',
            function: '#2ecc71',
            method: '#f39c12'
        };
        
        // Initialize the visualization
        this.init();
    }
    
    init() {
        // Clear any existing content
        this.container.selectAll("*").remove();
        
        // Create SVG element
        this.svg = this.container
            .append("svg")
            .attr("width", "100%")
            .attr("height", "100%")
            .attr("viewBox", `0 0 ${this.width} ${this.height}`)
            .style("background", "linear-gradient(135deg, #667eea 0%, #764ba2 100%)");
        
        // Create zoom behavior
        this.zoom = d3.zoom()
            .scaleExtent([0.1, 4])
            .on("zoom", (event) => {
                this.g.attr("transform", event.transform);
            });
        
        this.svg.call(this.zoom);
        
        // Create main group for all elements
        this.g = this.svg.append("g");
        
        // Create groups for different elements
        this.linkGroup = this.g.append("g").attr("class", "links");
        this.nodeGroup = this.g.append("g").attr("class", "nodes");
        this.labelGroup = this.g.append("g").attr("class", "labels");
        
        // Create tooltip
        this.tooltip = d3.select("body")
            .append("div")
            .attr("class", "tooltip")
            .style("opacity", 0);
        
        // Add legend
        this.createLegend();
        
        // Add loading spinner
        this.showLoading();
    }
    
    showLoading() {
        this.loading = this.svg.append("g")
            .attr("class", "viz-loading")
            .attr("transform", `translate(${this.width/2}, ${this.height/2})`);
        
        this.loading.append("circle")
            .attr("class", "viz-spinner")
            .attr("r", 25)
            .style("fill", "none")
            .style("stroke", "rgba(255,255,255,0.3)")
            .style("stroke-width", "4px")
            .style("stroke-dasharray", "120px")
            .style("animation", "spin 1s linear infinite");
        
        this.loading.append("text")
            .attr("text-anchor", "middle")
            .attr("dy", "3em")
            .style("fill", "white")
            .style("font-size", "14px")
            .text("Processing code structure...");
    }
    
    hideLoading() {
        if (this.loading) {
            this.loading.remove();
        }
    }
    
    render(data) {
        this.hideLoading();
        
        if (!data || !data.nodes || !data.links) {
            console.error('Invalid visualization data provided');
            return;
        }
        
        this.nodes = data.nodes.map(d => ({...d}));
        this.links = data.links.map(d => ({...d}));
        
        // Clear existing elements
        this.linkGroup.selectAll("*").remove();
        this.nodeGroup.selectAll("*").remove();
        this.labelGroup.selectAll("*").remove();
        
        // Create force simulation
        this.simulation = d3.forceSimulation(this.nodes)
            .force("link", d3.forceLink(this.links).id(d => d.id).distance(100))
            .force("charge", d3.forceManyBody().strength(-300))
            .force("center", d3.forceCenter(this.width / 2, this.height / 2))
            .force("collision", d3.forceCollide().radius(d => this.getNodeRadius(d) + 2));
        
        // Create links
        this.link = this.linkGroup
            .selectAll("line")
            .data(this.links)
            .enter()
            .append("line")
            .attr("class", "link")
            .style("stroke", "rgba(255,255,255,0.3)")
            .style("stroke-width", 2);
        
        // Create nodes
        this.node = this.nodeGroup
            .selectAll("circle")
            .data(this.nodes)
            .enter()
            .append("circle")
            .attr("class", d => `node node-${d.type} ${d.documented ? 'node-documented' : 'node-undocumented'}`)
            .attr("r", d => this.getNodeRadius(d))
            .style("fill", d => this.getNodeColor(d))
            .style("opacity", d => d.documented ? 1 : 0.6)
            .style("stroke", d => d.documented ? "none" : "#fff")
            .style("stroke-width", d => d.documented ? 0 : 1)
            .style("stroke-dasharray", d => d.documented ? "none" : "3,3")
            .call(this.drag())
            .on("click", (event, d) => this.selectNode(event, d))
            .on("mouseover", (event, d) => this.showTooltip(event, d))
            .on("mouseout", () => this.hideTooltip());
        
        // Create labels
        this.label = this.labelGroup
            .selectAll("text")
            .data(this.nodes)
            .enter()
            .append("text")
            .attr("class", "node-label")
            .attr("text-anchor", "middle")
            .attr("dy", ".35em")
            .style("font-size", d => this.getLabelSize(d))
            .style("fill", "#ffffff")
            .style("font-weight", "600")
            .style("text-shadow", "1px 1px 2px rgba(0,0,0,0.7)")
            .style("pointer-events", "none")
            .text(d => this.truncateText(d.name, this.getNodeRadius(d)));
        
        // Start simulation
        this.simulation.on("tick", () => this.tick());
        
        // Store reference for external access
        window.visualization = this;
    }
    
    tick() {
        this.link
            .attr("x1", d => d.source.x)
            .attr("y1", d => d.source.y)
            .attr("x2", d => d.target.x)
            .attr("y2", d => d.target.y);
        
        this.node
            .attr("cx", d => d.x)
            .attr("cy", d => d.y);
        
        this.label
            .attr("x", d => d.x)
            .attr("y", d => d.y);
    }
    
    getNodeRadius(d) {
        const baseSize = 8;
        switch(d.type) {
            case 'file':
                return Math.max(baseSize + 4, Math.min(d.size || baseSize, 20));
            case 'class':
                return Math.max(baseSize + 2, Math.min((d.method_count || 1) * 2 + baseSize, 16));
            case 'function':
            case 'method':
                return Math.max(baseSize, Math.min((d.complexity || 1) * 1.5 + baseSize, 14));
            default:
                return baseSize;
        }
    }
    
    getNodeColor(d) {
        const baseColor = this.colors[d.type] || '#95a5a6';
        if (d.documented) {
            return baseColor;
        } else {
            return d3.color(baseColor).brighter(0.5);
        }
    }
    
    getLabelSize(d) {
        const radius = this.getNodeRadius(d);
        if (radius > 15) return "12px";
        if (radius > 10) return "10px";
        return "8px";
    }
    
    truncateText(text, maxRadius) {
        const maxLength = Math.floor(maxRadius / 2);
        if (text.length <= maxLength) return text;
        return text.substring(0, maxLength - 2) + "..";
    }
    
    selectNode(event, d) {
        // Remove previous selection
        this.node.classed("selected", false);
        
        // Add selection to clicked node
        d3.select(event.target).classed("selected", true);
        this.selectedNode = d;
        
        // Update details panel
        this.updateDetailsPanel(d);
    }
    
    updateDetailsPanel(d) {
        const detailsPanel = document.getElementById('details-panel');
        if (!detailsPanel) return;
        
        let content = `
            <div class="card border-0">
                <div class="card-header bg-${this.getBootstrapColor(d.type)} text-white">
                    <h6 class="mb-0">
                        <i class="fas fa-${this.getTypeIcon(d.type)} me-2"></i>
                        ${d.name}
                    </h6>
                </div>
                <div class="card-body">
                    <p><strong>Type:</strong> <span class="badge bg-secondary">${d.type}</span></p>
                    <p><strong>Documented:</strong> 
                        ${d.documented ? 
                            '<span class="badge bg-success">Yes</span>' : 
                            '<span class="badge bg-danger">No</span>'
                        }
                    </p>
        `;
        
        if (d.type === 'file') {
            content += `
                <p><strong>Lines of Code:</strong> ${d.lines_of_code || 'N/A'}</p>
                <p><strong>Coverage:</strong> ${d.coverage ? d.coverage.toFixed(1) + '%' : 'N/A'}</p>
            `;
        } else if (d.type === 'class') {
            content += `
                <p><strong>Methods:</strong> ${d.method_count || 0}</p>
                <p><strong>File:</strong> ${d.file || 'N/A'}</p>
            `;
        } else if (d.type === 'function' || d.type === 'method') {
            content += `
                <p><strong>Complexity:</strong> 
                    <span class="badge ${this.getComplexityColor(d.complexity)}">${d.complexity || 1}</span>
                </p>
                <p><strong>File:</strong> ${d.file || 'N/A'}</p>
                ${d.class ? `<p><strong>Class:</strong> ${d.class}</p>` : ''}
            `;
        }
        
        content += `
                </div>
            </div>
        `;
        
        detailsPanel.innerHTML = content;
    }
    
    getBootstrapColor(type) {
        const colorMap = {
            'file': 'primary',
            'class': 'danger',
            'function': 'success',
            'method': 'warning'
        };
        return colorMap[type] || 'secondary';
    }
    
    getTypeIcon(type) {
        const iconMap = {
            'file': 'file-code',
            'class': 'cube',
            'function': 'function',
            'method': 'cog'
        };
        return iconMap[type] || 'circle';
    }
    
    getComplexityColor(complexity) {
        if (!complexity) return 'bg-secondary';
        if (complexity <= 5) return 'bg-success';
        if (complexity <= 10) return 'bg-warning';
        return 'bg-danger';
    }
    
    showTooltip(event, d) {
        let content = `<h6>${d.name}</h6>`;
        content += `<p>Type: ${d.type}</p>`;
        content += `<p>Documented: ${d.documented ? 'Yes' : 'No'}</p>`;
        
        if (d.complexity) {
            content += `<p>Complexity: ${d.complexity}</p>`;
        }
        if (d.coverage) {
            content += `<p>Coverage: ${d.coverage.toFixed(1)}%</p>`;
        }
        
        this.tooltip.transition()
            .duration(200)
            .style("opacity", .9);
        
        this.tooltip.html(content)
            .style("left", (event.pageX + 10) + "px")
            .style("top", (event.pageY - 28) + "px");
    }
    
    hideTooltip() {
        this.tooltip.transition()
            .duration(500)
            .style("opacity", 0);
    }
    
    createLegend() {
        const legendData = [
            { type: 'file', color: this.colors.file, label: 'Files' },
            { type: 'class', color: this.colors.class, label: 'Classes' },
            { type: 'function', color: this.colors.function, label: 'Functions' },
            { type: 'method', color: this.colors.method, label: 'Methods' }
        ];
        
        const legend = this.svg.append("g")
            .attr("class", "legend")
            .attr("transform", `translate(20, 20)`);
        
        const legendItems = legend.selectAll(".legend-item")
            .data(legendData)
            .enter()
            .append("g")
            .attr("class", "legend-item")
            .attr("transform", (d, i) => `translate(0, ${i * 25})`);
        
        legendItems.append("circle")
            .attr("r", 8)
            .style("fill", d => d.color);
        
        legendItems.append("text")
            .attr("x", 20)
            .attr("y", 0)
            .attr("dy", "0.35em")
            .style("fill", "white")
            .style("font-size", "12px")
            .style("font-weight", "500")
            .text(d => d.label);
    }
    
    drag() {
        return d3.drag()
            .on("start", (event, d) => {
                if (!event.active) this.simulation.alphaTarget(0.3).restart();
                d.fx = d.x;
                d.fy = d.y;
            })
            .on("drag", (event, d) => {
                d.fx = event.x;
                d.fy = event.y;
            })
            .on("end", (event, d) => {
                if (!event.active) this.simulation.alphaTarget(0);
                d.fx = null;
                d.fy = null;
            });
    }
}

// Initialize visualization function
function initializeVisualization(data) {
    try {
        const visualizer = new CodeDocumentationVisualizer('visualization-container');
        visualizer.render(data);
        return visualizer;
    } catch (error) {
        console.error('Error initializing visualization:', error);
        
        // Show error message
        document.getElementById('visualization-container').innerHTML = `
            <div class="d-flex justify-content-center align-items-center h-100">
                <div class="text-center text-white">
                    <i class="fas fa-exclamation-triangle fa-3x mb-3"></i>
                    <h5>Visualization Error</h5>
                    <p>Failed to render the code visualization.</p>
                    <p class="small">Check the console for more details.</p>
                </div>
            </div>
        `;
    }
}
