const Card = ({ children, className = '', glow = false, ...props }) => {
  return (
    <div
      className={`
        bg-cyber-darker/60 backdrop-blur-xl 
        border border-cyber-gray/30 
        rounded-2xl p-6
        transition-all duration-300
        ${glow ? 'hover:shadow-neon hover:border-cyber-cyan/50' : 'hover:border-cyber-gray/50'}
        ${className}
      `}
      {...props}
    >
      {children}
    </div>
  );
};

export default Card;

