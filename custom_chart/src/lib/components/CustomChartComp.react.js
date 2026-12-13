import React, {useEffect, useRef} from 'react';
import PropTypes from 'prop-types';
import * as d3 from 'd3';

const width = 640; // the drawing is 640 wide, the svg scales to fit the box

/**
 * draws a tree with d3: root > category > sub-category.
 * leaf color shows loss (orange) or profit (blue).
 * click a leaf to select it. the name goes back to dash in the `selected` prop.
 */
const CustomChartComp = (props) => {
    const {id, data, selected, height, setProps} = props;
    const svgRef = useRef(null);

    // draw the tree again whenever the data or the selection changes
    useEffect(() => {
        const svg = d3.select(svgRef.current);
        svg.selectAll('*').remove();

        if (!data || !data.children) {
            return;
        }

        // 1. make the tree layout
        const rootNode = d3.hierarchy(data);
        const layout = d3.tree().size([height - 40, width - 230]);
        layout(rootNode);

        const lines = rootNode.links();
        const nodes = rootNode.descendants();

        // the tree goes left to right, so x and y are swapped below
        const g = svg.append('g').attr('transform', 'translate(100, 30)');

        // 2. draw the lines between parents and children
        g.selectAll('line').data(lines).join('line')
            .attr('x1', (d) => d.source.y)
            .attr('y1', (d) => d.source.x)
            .attr('x2', (d) => d.target.y)
            .attr('y2', (d) => d.target.x)
            .attr('stroke', 'gray');

        // 3. draw the circles, orange for a loss and blue for a profit
        const circles = g.selectAll('circle').data(nodes).join('circle')
            .attr('cx', (d) => d.y)
            .attr('cy', (d) => d.x)
            .attr('r', 8)
            .attr('fill', (d) => {
                if (d.children) {
                    return 'lightgray';
                }
                if (d.data.profit < 0) {
                    return 'orange';
                }
                return 'steelblue';
            })
            .attr('stroke', (d) => {
                if (d.data.name === selected) {
                    return 'black';
                }
                return 'white';
            })
            .attr('stroke-width', (d) => {
                if (d.data.name === selected) {
                    return 3;
                }
                return 1;
            })
            .attr('opacity', (d) => {
                if (selected && !d.children && d.data.name !== selected) {
                    return 0.35;
                }
                return 1;
            });

        // only the leaves (sub-categories) can be clicked
        const leaves = circles.filter((d) => !d.children).style('cursor', 'pointer');

        // hover text, the browser shows this by itself
        leaves.append('title')
            .text((d) => `${d.data.name}\nSales: $${Math.round(d.data.sales).toLocaleString()}\nProfit: $${Math.round(d.data.profit).toLocaleString()}`);

        // click a leaf to select it, click it again to clear
        leaves.on('click', (event, d) => {
            // stop the click so the svg does not think it was empty space
            event.stopPropagation();
            if (d.data.name === selected) {
                setProps({selected: null});
            } else {
                setProps({selected: d.data.name});
            }
        });

        // click empty space to clear the selection
        svg.on('click', () => {
            if (selected) {
                setProps({selected: null});
            }
        });

        // 4. draw the names
        // leaves go to the right and the other names end at their circle
        // the last category goes below its circle and the other categories go above
        const lastCategory = rootNode.children[rootNode.children.length - 1];

        g.selectAll('text').data(nodes).join('text')
            .attr('x', (d) => {
                if (d.depth === 0) {
                    return d.y - 14;
                }
                if (d.children) {
                    return d.y + 8;
                }
                return d.y + 14;
            })
            .attr('y', (d) => {
                if (d === lastCategory) {
                    return d.x + 28;
                }
                if (d.children && d.depth === 1) {
                    return d.x - 16;
                }
                return d.x + 4;
            })
            .attr('text-anchor', (d) => {
                if (d.children) {
                    return 'end';
                }
                return 'start';
            })
            .attr('font-weight', (d) => {
                if (d.children) {
                    return 'bold';
                }
                return 'normal';
            })
            .attr('font-size', 12)
            .style('pointer-events', 'none')
            .text((d) => d.data.name);
    }, [data, selected, height]);

    return (
        <div id={id}>
            <p style={{fontSize: 12, margin: 0}}>
                <span style={{color: 'orange', marginRight: 20}}>● Loss</span>
                <span style={{color: 'steelblue', marginRight: 20}}>● Profit</span>
                Click a sub-category to filter the other charts. Click empty space to clear.
            </p>
            <svg ref={svgRef} width="100%" viewBox={`0 0 ${width} ${height}`} />
        </div>
    );
};

CustomChartComp.defaultProps = {
    height: 420,
    selected: null,
};

CustomChartComp.propTypes = {
    /**
     * the id used to find this component in dash callbacks.
     */
    id: PropTypes.string,

    /**
     * the tree to draw. the root has `children` (categories) and each category has
     * `children` (sub-categories). each sub-category needs `name`, `sales` and `profit`.
     */
    data: PropTypes.object,

    /**
     * the sub-category that was clicked (null when nothing is selected).
     */
    selected: PropTypes.string,

    /**
     * height of the chart in pixels.
     */
    height: PropTypes.number,

    /**
     * dash gives the component this function so it can send changes back.
     */
    setProps: PropTypes.func,
};

export default CustomChartComp;
