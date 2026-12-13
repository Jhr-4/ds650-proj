import React, {useEffect, useRef} from 'react';
import PropTypes from 'prop-types';
import {hierarchy, tree, linkHorizontal, select, scaleSqrt, interpolateRgb} from 'd3';

const ORANGE = '#F28E2B'; // loss
const BLUE = '#4E79A7'; // profit
const GREY = '#D9D9D9'; // close to zero
const WIDTH = 640; // the drawing is 640 wide and the svg scales to fit the box

/**
 * draws a tree with d3: root > category > sub-category.
 * leaf color is profit (orange = loss, blue = profit) and leaf size is sales.
 * click a leaf to select it. the name goes back to dash in the `selected` prop.
 */
const CustomChartComp = (props) => {
    const {id, data, selected, height, setProps} = props;
    const svgRef = useRef(null);

    // draw the tree again whenever the data or the selection changes
    useEffect(() => {
        const svg = select(svgRef.current);
        svg.selectAll('*').remove();

        if (!data || !data.children || data.children.length === 0) {
            svg.append('text')
                .attr('x', 12)
                .attr('y', 28)
                .attr('font-size', 13)
                .attr('fill', '#666666')
                .text('No data to show');
            return;
        }

        const margin = {top: 30, right: 130, bottom: 10, left: 56};
        const innerWidth = WIDTH - margin.left - margin.right;
        const innerHeight = height - margin.top - margin.bottom;

        const root = hierarchy(data);
        tree().size([innerHeight, innerWidth])(root);

        const leaves = root.leaves();
        const biggestSales = Math.max(...leaves.map((d) => d.data.sales || 0), 1);
        const biggestProfit = Math.max(...leaves.map((d) => Math.abs(d.data.profit || 0)), 1);
        const radius = scaleSqrt().domain([0, biggestSales]).range([3, 14]);

        const profitOf = (d) => d.leaves().reduce((sum, leaf) => sum + (leaf.data.profit || 0), 0);
        const colorOf = (profit) => {
            // the power makes small profits and losses easier to see
            const t = Math.min(1, Math.pow(Math.abs(profit) / biggestProfit, 0.6));
            return interpolateRgb(GREY, profit < 0 ? ORANGE : BLUE)(t);
        };
        const sizeOf = (d) => (d.height === 0 ? radius(d.data.sales || 0) : 8);

        const g = svg.append('g').attr('transform', `translate(${margin.left},${margin.top})`);

        // lines between parents and children
        g.selectAll('path')
            .data(root.links())
            .enter()
            .append('path')
            .attr('fill', 'none')
            .attr('stroke', '#b5b5b5')
            .attr('stroke-width', 1.2)
            .attr('d', linkHorizontal().x((d) => d.y).y((d) => d.x));

        // one group per node
        const node = g.selectAll('g.node')
            .data(root.descendants())
            .enter()
            .append('g')
            .attr('class', 'node')
            .attr('transform', (d) => `translate(${d.y},${d.x})`);

        node.append('circle')
            .attr('r', sizeOf)
            .attr('fill', (d) => (d.depth === 0 ? '#EDEDED' : colorOf(profitOf(d))))
            .attr('stroke', (d) => {
                if (d.depth === 0) {
                    return '#888888';
                }
                return d.height === 0 && d.data.name === selected ? '#000000' : '#ffffff';
            })
            .attr('stroke-width', (d) => (d.height === 0 && d.data.name === selected ? 3 : 1.2))
            .attr('opacity', (d) => (d.height === 0 && selected && d.data.name !== selected ? 0.35 : 1))
            .style('cursor', (d) => (d.height === 0 ? 'pointer' : 'default'));

        // hover text, the browser shows this by itself
        node.append('title').text((d) => {
            const sales = d.leaves().reduce((sum, leaf) => sum + (leaf.data.sales || 0), 0);
            const profit = profitOf(d);
            return `${d.data.name}\nSales: $${Math.round(sales).toLocaleString()}\nProfit: $${Math.round(profit).toLocaleString()}`;
        });

        // click a leaf to select it, click it again to clear
        node.filter((d) => d.height === 0).on('click', (event, d) => {
            if (setProps) {
                setProps({selected: d.data.name === selected ? null : d.data.name});
            }
        });

        // names: leaves go to the right, the others sit above their dot
        node.append('text')
            .attr('font-size', 12)
            .attr('fill', '#222222')
            .attr('font-weight', (d) => (d.height === 0 ? 400 : 600))
            .attr('text-anchor', (d) => (d.height === 0 ? 'start' : 'middle'))
            .attr('x', (d) => (d.height === 0 ? sizeOf(d) + 6 : 0))
            .attr('y', (d) => (d.height === 0 ? 4 : -14))
            .style('pointer-events', 'none')
            .text((d) => d.data.name);
    }, [data, selected, height]);

    const dot = (color) => ({
        display: 'inline-block',
        width: 11,
        height: 11,
        borderRadius: '50%',
        background: color,
        marginRight: 5,
    });

    return (
        <div id={id} style={{width: '100%', fontFamily: 'Arial, sans-serif'}}>
            <div style={{fontSize: 12, color: '#555555', padding: '0 4px 4px'}}>
                <span style={{marginRight: 14}}><span style={dot(ORANGE)} />Loss</span>
                <span style={{marginRight: 14}}><span style={dot(BLUE)} />Profit</span>
                <span>Dot size = total sales. Click a sub-category to select it.</span>
            </div>
            <svg ref={svgRef} width="100%" viewBox={`0 0 ${WIDTH} ${height}`} />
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
